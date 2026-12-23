"""Exercise a private disposable Compose installation and restore on a Docker host."""
import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from scripts.release import ROOT, Stack, backup, deploy, restore
from tests.test_migrations import make_legacy

# Runs inside the API image against a separate empty PostgreSQL database.
UPGRADE_CHECK = """
import os
from sqlalchemy import create_engine, inspect, text
from scripts import schema_v1, schema_v2
from scripts.migrate import migrate
engine = create_engine(os.environ["DATABASE_URL"].rsplit("/", 1)[0] + "/upgrade_check")
schema_v1.schema.create_all(engine)
with engine.begin() as db:
    for statement in (
        "CREATE TABLE cc_schema_version (revision INTEGER PRIMARY KEY)",
        "INSERT INTO cc_schema_version VALUES (1)",
        "INSERT INTO users(id,email,password_hash,role,is_active) VALUES (7,'a@example.test','x','vendor',true)",
        "INSERT INTO vendors(id,owner_user_id,business_name,business_type,slug,whatsapp_number,is_active) "
        "VALUES (11,7,'Shop','Books','shop','12025550123',true)",
        "INSERT INTO products(id,vendor_id,name,selling_price,stock_status,is_active) "
        "VALUES (13,11,'Book',24.25,'in_stock',true)",
        "INSERT INTO orders(id,vendor_id,product_id,customer_name,customer_phone,quantity,unit_price,total_price,status) "
        "VALUES (17,11,13,'A','12025550125',2,24.25,48.50,'packed')",
    ):
        db.execute(text(statement))
migrate(engine)
migrate(engine)
with engine.connect() as db:
    row = db.execute(text("SELECT status, total_price, kind, product_name FROM orders")).one()
    assert (row.status, str(row.total_price), row.kind, row.product_name) == ("packed", "48.50", "product", "Book"), row
    assert db.scalar(text("SELECT count(*) FROM order_events WHERE order_id=17 AND status='initiated'")) == 1
    for name, table in schema_v2.schema.tables.items():
        assert {c["name"] for c in inspect(db).get_columns(name)} == set(table.columns.keys()), name
"""


def call(address, path, body=None, method=None, headers=None):
    """Return status, JSON body and response headers without raising for refusals."""
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(f"http://{address}/api/v1{path}", data=data, method=method, headers={
        "Content-Type": "application/json", "X-Requested-With": "CustomerConnect", **(headers or {})})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read()
            return response.status, json.loads(raw) if raw else None, response.headers
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read()), error.headers


def exercise_orders(stack, address):
    """Place, race, track and fulfil synthetic orders through Caddy and PostgreSQL."""
    password = secrets.token_urlsafe(18)
    account = {"email": "rehearsal@example.com", "password": password, "business_name": "Rehearsal Loom",
               "business_type": "Textiles", "whatsapp_number": "+12025550123"}
    status, _, headers = call(address, "/auth/register/vendor", account)
    assert status in (200, 201), status
    cookie = headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "Secure" in cookie and "samesite" in cookie.lower()
    signed_in = {"Cookie": cookie.split(";")[0]}
    status, product, _ = call(address, "/products", {"name": "Runner", "selling_price": "750.00"}, headers=signed_in)
    assert status in (200, 201), product
    order = {"product_id": product["id"], "customer_name": "Test buyer", "customer_phone": "+12025550125", "quantity": 2}

    def place(key):
        return call(address, "/orders", order, headers={"Idempotency-Key": key})

    with ThreadPoolExecutor(8) as pool:
        same = str(uuid.uuid4())
        results = list(pool.map(place, [same] * 8))
    assert all(code in (200, 201) for code, _, _ in results), [code for code, _, _ in results]
    assert len({body["id"] for _, body, _ in results}) == 1, "Concurrent retries created several orders"
    placed = results[0][1]
    token = {"X-Order-Token": placed["tracking_token"]}
    assert stack.psql(f"SELECT count(*) FROM order_events WHERE order_id={placed['id']}") == b"1"
    status_path = f"/orders/{placed['id']}/status"
    # The customer cancels while the vendor confirms: exactly one may win.
    with ThreadPoolExecutor(2) as pool:
        cancel = pool.submit(call, address, "/orders/track/cancel", {"reason": None}, "POST", token)
        confirm = pool.submit(call, address, status_path, {"status": "confirmed"}, "PATCH", signed_in)
        codes = sorted((cancel.result()[0], confirm.result()[0]))
    assert codes[0] == 200 and codes[1] in (400, 409, 422), codes
    placed = place(str(uuid.uuid4()))[1]
    token = {"X-Order-Token": placed["tracking_token"]}
    for step in ("confirmed", "preparing", "packed", "out_for_delivery", "delivered"):
        code, body, _ = call(address, f"/orders/{placed['id']}/status", {"status": step}, "PATCH", signed_in)
        assert code == 200, body
    code, view, headers = call(address, "/orders/track", headers=token)
    assert code == 200 and view["status"] == "delivered" and "no-store" in headers.get("Cache-Control", "")
    assert "12025550125" not in json.dumps(view)
    assert call(address, "/orders/track", headers={"X-Order-Token": "A" * 43})[0] == 404
    code, _, _ = call(address, "/orders/track/feedback", {"rating": 5}, headers=token)
    assert code in (200, 201, 202)
    # Operator tools run from the released image.
    listing = stack.run("run", "--rm", "-T", "--no-deps", "api", "python", "-m", "scripts.feedback", "list",
                        capture_output=True, text=True).stdout
    assert "5" in listing
    vendor = call(address, "/vendors/me", headers=signed_in)[1]
    issued = stack.run("run", "--rm", "-T", "--no-deps", "api", "python", "-m", "scripts.vendor_password",
                       "--id", str(vendor["id"]), "--slug", vendor["slug"], capture_output=True, text=True).stdout
    assert call(address, "/vendors/me", headers=signed_in)[0] == 401, "Reset must end existing sessions"
    assert call(address, "/auth/login", {"email": account["email"], "password": password})[0] == 401
    assert any(call(address, "/auth/login", {"email": account["email"], "password": word})[0] == 200
               for word in issued.split() if len(word) >= 12), "Temporary password was not accepted"
    return placed["tracking_token"], placed["id"]


def rehearsal():
    tag = "rehearsal-" + secrets.token_hex(6)
    with tempfile.TemporaryDirectory() as directory:
        home = Path(directory)
        env_file = home / "runtime.env"
        values = {
            "DOMAIN": "qa.example.invalid", "POSTGRES_PASSWORD": secrets.token_hex(32),
            "PG_ADMIN_PASSWORD": secrets.token_hex(32), "JWT_SECRET": secrets.token_hex(32),
            "RELEASE": tag, "EDGE_BIND": "127.0.0.1", "HTTP_PORT": "0", "HTTPS_PORT": "0",
            "SITE_ADDRESS": "http://:80",
        }
        for name in values:
            os.environ.pop(name, None)  # This process owns its test configuration.
        env_file.write_text("".join(f"{name}={value}\n" for name, value in values.items()), encoding="utf-8")
        source = Stack(env_file, "cc-" + tag)
        target = Stack(env_file, "cc-restore-" + tag)
        next_env = home / "second.env"
        next_env.write_text(env_file.read_text(encoding="utf-8").replace(f"RELEASE={tag}\n", f"RELEASE={tag}-b\n"),
                            encoding="utf-8")
        next_release = Stack(next_env, "cc-" + tag)
        snapshot = home / "snapshot"
        legacy = home / "legacy.db"
        make_legacy(legacy).dispose()
        try:
            deploy(source, None)
            source.run("run", "--rm", "-T", "--no-deps", "migrate")
            source.run("run", "--rm", "-T", "--no-deps", "-v", f"{legacy}:/fixture.db:ro",
                       "api", "python", "-m", "scripts.import_sqlite", "/fixture.db")
            assert source.psql("SELECT max(id) FROM orders") == b"17"
            assert source.psql("SELECT nextval(pg_get_serial_sequence('orders','id'))") == b"18"
            source.media("python", "-c", "from pathlib import Path; "
                         "Path('/app/data/uploads/fixture.txt').write_text('media recovery fixture')")
            address = source.run("port", "caddy", "80", capture_output=True, text=True).stdout.strip()
            for path in ("/", "/brand-board", "/stores/qa-shop", "/api/v1/ready"):
                with urllib.request.urlopen(f"http://{address}{path}", timeout=15) as response:
                    assert response.status == 200, path
            with urllib.request.urlopen(f"http://{address}/track", timeout=15) as response:
                for name in ("Content-Security-Policy", "Strict-Transport-Security", "X-Content-Type-Options"):
                    assert response.headers.get(name), name
            source.run("exec", "-T", "postgres", "createdb", "-U", "postgres", "-O", "customer_connect", "upgrade_check")
            source.run("run", "--rm", "-T", "--no-deps", "api", "python", "-c", UPGRADE_CHECK)
            tracking_token, tracked_id = exercise_orders(source, address)
            logs = source.run("logs", "--no-color", capture_output=True).stdout
            assert tracking_token.encode() not in logs and b"12025550125" not in logs, "Private data reached the logs"
            order_count = source.psql("SELECT COUNT(*) FROM orders")
            backup(source, snapshot)
            restore(target, snapshot)
            assert target.psql("SELECT total_price FROM orders WHERE id=17 AND vendor_id=11") == b"48.50"
            assert target.psql("SELECT COUNT(*) FROM vendors") == b"2"
            assert target.psql(f"SELECT COUNT(*) FROM order_events WHERE order_id={tracked_id}") == b"6"
            assert target.psql("SELECT COUNT(*) FROM feedback") == b"1"
            assert target.media("cat", "/app/data/uploads/fixture.txt", capture_output=True).stdout == b"media recovery fixture"
            try:
                restore(target, snapshot)
            except ValueError as error:
                assert "already contains tables" in str(error)
            else:
                raise AssertionError("Non-empty restore destination was accepted")
            # Deploy a second labelled release, then prove the previous image IDs return.
            def images(stack):
                return stack.run("images", "-q", "api", "web", capture_output=True).stdout.splitlines()

            original_images = images(source)
            assert len(original_images) == 2
            deploy(next_release, home / "pre-upgrade-snapshot")
            assert set(images(next_release)).isdisjoint(original_images)
            deploy(source, home / "rollback-snapshot", rollback=True)
            assert set(images(source)) == set(original_images)
            assert source.psql("SELECT COUNT(*) FROM orders") == order_count
            print("Private release, HTTP smoke, SQLite import, revision upgrade, concurrent orders, tracking, "
                  "account recovery, PostgreSQL backup/restore and two-release rollback passed.")
        finally:
            for stack in (source, target):
                stack.run("down", "--volumes", "--remove-orphans")
            for release in (tag, tag + "-b"):
                for name in ("api", "web"):
                    image = f"customer-connect-{name}:{release}"
                    if subprocess.run(["docker", "image", "inspect", image], capture_output=True, check=False).returncode == 0:
                        subprocess.run(["docker", "image", "rm", image], check=True)


if __name__ == "__main__":
    # Windows sync providers may tag ordinary files as reparse points, which
    # BuildKit cannot archive. Stage only release inputs, outside the sync tree.
    if os.name == "nt" and not os.environ.get("CC_REHEARSAL_STAGED"):
        with tempfile.TemporaryDirectory() as stage:
            dest = Path(stage)
            skip = shutil.ignore_patterns("node_modules", ".next", "__pycache__", ".pytest_cache",
                                          ".ruff_cache", ".env*", "*.tsbuildinfo", "test-results", "playwright-report")
            for folder in ("apps", "scripts", "infra", "tests"):
                shutil.copytree(ROOT / folder, dest / folder, copy_function=shutil.copyfile, ignore=skip)
            for file in ("compose.production.yml", ".dockerignore", "requirements.txt"):
                shutil.copyfile(ROOT / file, dest / file)
            subprocess.run([sys.executable, "-m", "scripts.rehearse"], cwd=dest, check=True,
                           env={**os.environ, "CC_REHEARSAL_STAGED": "1"})
    else:
        rehearsal()
