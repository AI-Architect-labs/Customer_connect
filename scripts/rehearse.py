"""Exercise a private disposable Compose installation and restore on a Docker host."""
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

from scripts.release import ROOT, Stack, backup, deploy, restore
from tests.test_migrations import make_legacy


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
            backup(source, snapshot)
            restore(target, snapshot)
            assert target.psql("SELECT total_price FROM orders WHERE id=17 AND vendor_id=11") == b"48.50"
            assert target.psql("SELECT COUNT(*) FROM vendors") == b"1"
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
            assert source.psql("SELECT COUNT(*) FROM orders") == b"1"
            print("Private release, HTTP smoke, SQLite import, PostgreSQL backup/restore and two-release rollback passed.")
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
