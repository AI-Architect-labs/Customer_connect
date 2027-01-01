"""HTTP contract tests using a disposable SQLite database and synthetic shops."""

from io import BytesIO
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from apps.backend.app.api.deps import get_db
from apps.backend.app.core.config import settings
from apps.backend.app.db.base import Base
from apps.backend.app.main import app
from apps.backend.app.models import Order, Vendor

BROWSER = {"X-Requested-With": "CustomerConnect", "Origin": "http://localhost:3000"}


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine)

    def local_db():
        with factory() as session:
            yield session

    app.dependency_overrides[get_db] = local_db
    monkeypatch.setattr(settings, "media_root", str(tmp_path / "media"))
    monkeypatch.setattr(settings, "public_api_origin", "https://shops.example.org")
    try:
        # Rate limits are per address and live as long as the process.
        yield TestClient(app, client=(f"test-{uuid4()}", 50000)), factory
    finally:
        app.dependency_overrides.pop(get_db)
        engine.dispose()


def registration(label):
    return dict(
        email=f"{label}@example.org",
        password="synthetic-test-password",
        business_name=f"Shop {label}",
        business_type="Food",
        city="Chennai",
        whatsapp_number="+91 98765 43210",
    )


def create_vendor(client, label):
    response = client.post("/api/v1/auth/register/vendor", json=registration(label))
    assert response.status_code == 201, response.text
    return {"Authorization": "Bearer " + response.json()["access_token"]}


def test_guest_order_and_vendor_isolation(isolated):
    client, factory = isolated
    seller = create_vendor(client, "seller")
    other = create_vendor(client, "other")
    product = client.post(
        "/api/v1/products",
        headers=seller,
        json={
            "name": "Mango pickle",
            "selling_price": "199.50",
            "offer_price": "179.00",
        },
    )
    assert product.status_code == 201
    product_id = product.json()["id"]
    target = f"/api/v1/products/{product_id}"
    assert client.get(target).json()["vendor_name"] == "Shop seller"
    assert (
        client.patch(target, headers=other, json={"name": "Other"}).status_code == 404
    )
    assert client.delete(target, headers=other).status_code == 404
    assert client.get("/api/v1/products/vendor/mine", headers=other).json() == []
    assert (
        client.get("/api/v1/products?q=mango&city=Chennai").json()[0]["id"]
        == product_id
    )
    assert client.get("/api/v1/products?q=mango&offset=1").json() == []
    assert len(client.get("/api/v1/vendors/brand-board?q=seller").json()) == 1
    assert client.get("/api/v1/vendors/shop-seller/products?q=missing").json() == []
    assert (
        client.get("/api/v1/vendors/shop-seller/products?q=mango").json()[0]["id"]
        == product_id
    )

    png = BytesIO()
    Image.new("RGB", (8, 8), "red").save(png, "PNG")
    response = client.post(
        target + "/image",
        headers=seller,
        files={"image": ("product.png", png.getvalue(), "image/png")},
    )
    assert response.status_code == 200, response.text
    image_url = response.json()["image_url"]
    assert image_url.startswith("https://shops.example.org/media/products/")
    assert (
        client.post(
            target + "/image",
            headers=seller,
            files={"image": ("empty.png", b"", "image/png")},
        ).status_code
        == 415
    )

    payload = {
        "product_id": product_id,
        "customer_name": "Guest User",
        "customer_phone": "9876500000",
        "quantity": 2,
    }
    key = {"Idempotency-Key": str(uuid4())}
    first = client.post("/api/v1/orders", json=payload, headers=key)
    assert first.status_code == 201, first.text
    order = first.json()
    assert order["total_price"] == "358.00"
    message = parse_qs(urlsplit(order["whatsapp_url"]).query)["text"][0]
    assert image_url in message
    assert (
        client.post("/api/v1/orders", json=payload, headers=key).json()["id"]
        == order["id"]
    )
    assert (
        client.post(
            "/api/v1/orders", json={**payload, "quantity": 3}, headers=key
        ).status_code
        == 409
    )
    assert client.get("/api/v1/orders/vendor", headers=other).json() == []
    status_path = f"/api/v1/orders/{order['id']}/status"
    assert (
        client.patch(
            status_path, headers=other, json={"status": "confirmed"}
        ).status_code
        == 404
    )
    assert (
        client.patch(
            status_path, headers=seller, json={"status": "confirmed"}
        ).status_code
        == 200
    )
    assert (
        client.patch(
            target, headers=seller, json={"stock_status": "out_of_stock"}
        ).status_code
        == 200
    )
    assert client.post("/api/v1/orders", json=payload).status_code == 409
    assert client.delete(target, headers=seller).status_code == 204
    assert client.get(target).status_code == 404
    with factory() as db:
        assert len(db.scalars(select(Order)).all()) == 1


def test_cookie_session_and_profile(isolated):
    client, _ = isolated
    response = client.post(
        "/api/v1/auth/register/vendor", json=registration("cookie"), headers=BROWSER
    )
    assert response.status_code == 201
    assert "httponly" in response.headers["set-cookie"].lower()
    assert "access_token" not in response.json()
    assert client.get("/api/v1/vendors/me").json()["whatsapp_number"]
    assert "whatsapp_number" not in client.get("/api/v1/vendors/shop-cookie").json()
    assert client.patch("/api/v1/vendors/me", json={"city": "Pune"}).status_code == 403
    assert (
        client.patch(
            "/api/v1/vendors/me", json={"city": "Pune"}, headers=BROWSER
        ).status_code
        == 200
    )
    for bad in (
        {"whatsapp_number": "wrong"},
        {"business_name": None},
        {"hero_video_url": "invalid"},
    ):
        assert (
            client.patch("/api/v1/vendors/me", json=bad, headers=BROWSER).status_code
            == 422
        )
    old_cookie = client.cookies.get("cc_session")
    assert client.post("/api/v1/auth/logout", headers=BROWSER).status_code == 204
    assert (
        client.get(
            "/api/v1/vendors/me", headers={"Cookie": f"cc_session={old_cookie}"}
        ).status_code
        == 401
    )
    credentials = {"email": "cookie@example.org", "password": "wrong-password"}
    assert client.post("/api/v1/auth/login", json=credentials).status_code == 401


def test_legacy_invalid_vendor_number_leaves_no_order(isolated):
    client, factory = isolated
    seller = create_vendor(client, "legacy")
    product = client.post(
        "/api/v1/products", headers=seller, json={"name": "Item", "selling_price": 10}
    ).json()
    with factory.begin() as db:
        db.scalar(select(Vendor)).whatsapp_number = "unknown"
    response = client.post(
        "/api/v1/orders",
        json={
            "product_id": product["id"],
            "customer_name": "Test Guest",
            "customer_phone": "9876500000",
        },
    )
    assert response.status_code == 409
    with factory() as db:
        assert db.scalar(select(Order.id)) is None


def test_discovery_filters_effective_prices_and_suspended_stores(isolated):
    from scripts.vendor_visibility import set_visibility

    client, factory = isolated
    owner = create_vendor(client, "weaver")
    ids = []
    for name, price, offer, stock in [
        ("Cotton runner", 90, None, "in_stock"),
        ("Indigo runner", 150, 70, "in_stock"),
        ("Linen runner", 110, None, "out_of_stock"),
    ]:
        result = client.post(
            "/api/v1/products",
            headers=owner,
            json={
                "name": name,
                "selling_price": price,
                "offer_price": offer,
                "stock_status": stock,
            },
        )
        assert result.status_code == 201
        ids.append(result.json()["id"])

    filtered = "/api/v1/products?q=runner&city=Chennai&stock_status=in_stock"
    assert [p["id"] for p in client.get(filtered + "&sort=price_asc").json()] == [
        ids[1],
        ids[0],
    ]
    assert [
        p["id"]
        for p in client.get(filtered + "&sort=price_desc&limit=1&offset=1").json()
    ] == [ids[1]]
    assert client.get("/api/v1/products?city=absent").json() == []
    assert client.get("/api/v1/products?limit=101").status_code == 422
    profile = client.get("/api/v1/vendors/me", headers=owner).json()
    with factory.begin() as db:
        set_visibility(db, profile["id"], profile["slug"], False)
    assert client.get("/api/v1/vendors/me", headers=owner).status_code == 401
    assert client.get("/api/v1/vendors/" + profile["slug"]).status_code == 404
    assert client.get(filtered).json() == []
    assert client.get(f"/api/v1/products/{ids[0]}").status_code == 404


def test_photos_can_live_in_the_database(isolated, tmp_path, monkeypatch):
    client, _ = isolated
    monkeypatch.setattr(settings, "media_storage", "database")
    monkeypatch.setattr("apps.backend.app.services.media.MAX_DATABASE_IMAGES", 1)
    seller = create_vendor(client, "dbphoto")
    product = client.post(
        "/api/v1/products", headers=seller, json={"name": "Vase", "selling_price": "90.00"}
    ).json()
    png = BytesIO()
    Image.new("RGB", (8, 8), "blue").save(png, "PNG")

    def upload():
        return client.post(
            f"/api/v1/products/{product['id']}/image",
            headers=seller,
            files={"image": ("vase.png", png.getvalue(), "image/png")},
        )

    response = upload()
    assert response.status_code == 200, response.text
    path = response.json()["image_url"].removeprefix("https://shops.example.org")
    served = client.get(path)
    assert served.headers["content-type"] == "image/webp"
    assert Image.open(BytesIO(served.content)).size == (8, 8)
    assert not (tmp_path / "media").exists()
    assert client.get(path.replace(".webp", "0.webp")).status_code == 404
    assert upload().status_code == 409


def test_vendor_uploads_and_removes_own_logo(isolated):
    client, _ = isolated
    seller = create_vendor(client, "logo")
    other = create_vendor(client, "nologo")
    png = BytesIO()
    Image.new("RGB", (30, 12), "green").save(png, "PNG")
    files = {"image": ("logo.png", png.getvalue(), "image/png")}
    url = "/api/v1/vendors/me/logo"
    assert client.post(url, files=files).status_code == 401
    saved = client.post(url, headers=seller, files=files)
    assert saved.status_code == 200, saved.text
    logo = saved.json()["logo_url"]
    assert logo.startswith("https://shops.example.org/media/products/")
    assert client.get(logo.removeprefix("https://shops.example.org")).status_code == 200
    assert client.get("/api/v1/vendors/shop-logo").json()["logo_url"] == logo
    assert client.get("/api/v1/vendors/me", headers=other).json()["logo_url"] is None
    bad = {"image": ("logo.png", b"not an image", "image/png")}
    assert client.post(url, headers=seller, files=bad).status_code == 415
    # Saving other details keeps the logo. Only an explicit null removes it.
    kept = client.patch("/api/v1/vendors/me", headers=seller, json={"city": "Guntur"})
    assert kept.json()["logo_url"] == logo
    gone = client.patch("/api/v1/vendors/me", headers=seller, json={"logo_url": None})
    assert gone.json()["logo_url"] is None
