"""Order progress, service enquiries, feedback and account recovery with synthetic shops."""

from datetime import date, timedelta
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import pytest
from sqlalchemy import select

from apps.backend.app.models import Feedback, Order, OrderEvent
from apps.backend.app.services.lifecycle import next_statuses, timeline

from .test_workflows import BROWSER, create_vendor, isolated, registration  # noqa: F401

API = "/api/v1"


def listing(client, seller, **extra):
    body = {"name": "Mango pickle", "selling_price": "200", **extra}
    response = client.post(f"{API}/products", headers=seller, json=body)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def place(client, product_id, key=None, **extra):
    body = {"product_id": product_id, "customer_name": "Guest User", "customer_phone": "9876500000", **extra}
    return client.post(f"{API}/orders", json=body, headers={"Idempotency-Key": key or str(uuid4())})


def track(client, token):
    return client.get(f"{API}/orders/track", headers={"X-Order-Token": token})


def move(client, seller, order_id, status, note=None):
    return client.patch(f"{API}/orders/{order_id}/status", headers=seller, json={"status": status, "note": note})


def test_customer_follows_a_private_timeline(isolated):  # noqa: F811
    client, factory = isolated
    seller = create_vendor(client, "seller")
    product = listing(client, seller)
    key = str(uuid4())
    order = place(client, product, key, delivery_address="12 Private Lane").json()
    token = order["tracking_token"]
    assert place(client, product, key, delivery_address="12 Private Lane").json()["tracking_token"] == token

    view = track(client, token)
    assert view.status_code == 200
    data = view.json()
    assert data["reference"] == f"CC-{order['id']}" and data["can_cancel"]
    assert [s["state"] for s in data["timeline"]] == ["current"] + ["upcoming"] * 5
    assert data["timeline"][0]["reached_at"].endswith(("Z", "+00:00"))
    # A forwarded link must not expose who ordered or where they live.
    for private in ("Guest User", "9876500000", "Private Lane"):
        assert private not in view.text

    assert move(client, seller, order["id"], "confirmed").status_code == 200
    # Skipping a step is allowed and is reported honestly.
    assert move(client, seller, order["id"], "packed", "Leaving at 5 pm").status_code == 200
    data = track(client, token).json()
    assert [s["state"] for s in data["timeline"]] == ["done", "done", "skipped", "current", "upcoming", "upcoming"]
    assert data["updates"][-1]["note"] == "Leaving at 5 pm"
    assert not data["can_cancel"]
    assert client.post(f"{API}/orders/track/cancel", json={}, headers={"X-Order-Token": token}).status_code == 409

    # The database never holds a usable link.
    with factory() as db:
        assert token not in {v for v in vars(db.scalar(select(Order))).values() if isinstance(v, str)}


def test_tracking_rejects_guesses_and_replaced_links(isolated):  # noqa: F811
    client, _ = isolated
    seller, other = create_vendor(client, "seller"), create_vendor(client, "other")
    product = listing(client, seller)
    key = str(uuid4())
    order = place(client, product, key).json()
    for guess in (str(order["id"]), f"CC-{order['id']}", "A" * 43, "' OR 1=1 --", ""):
        assert track(client, guess).status_code in {404, 422}
    assert client.get(f"{API}/orders/track").status_code == 422
    path = f"{API}/orders/{order['id']}/tracking-link"
    assert client.post(path, headers=other).status_code == 404
    assert client.post(path).status_code == 401
    fresh = client.post(path, headers=seller).json()["tracking_token"]
    assert track(client, order["tracking_token"]).status_code == 404
    assert track(client, fresh).json()["reference"] == f"CC-{order['id']}"
    # A late checkout retry must not hand out the dead link.
    assert place(client, product, key).json()["tracking_token"] is None


def test_vendor_transitions(isolated):  # noqa: F811
    client, factory = isolated
    seller, other = create_vendor(client, "seller"), create_vendor(client, "other")
    order = place(client, listing(client, seller)).json()["id"]
    assert move(client, other, order, "confirmed").status_code == 404
    assert move(client, seller, order, "completed").status_code == 409
    assert move(client, seller, order, "teleported").status_code == 422
    assert move(client, seller, order, "delivered").status_code == 200
    # One step back corrects a mis-tap. Repeating a status adds nothing.
    corrected = move(client, seller, order, "initiated").json()
    assert corrected["status_label"] == "Order placed"
    assert len(move(client, seller, order, "initiated").json()["updates"]) == 3
    assert move(client, seller, order, "cancelled", "Out of mangoes").status_code == 200
    assert move(client, seller, order, "confirmed").status_code == 409
    inbox = f"{API}/orders/vendor"
    assert client.get(inbox + "?state=open", headers=seller).json() == []
    finished = client.get(inbox + "?state=finished", headers=seller).json()
    assert finished[0]["next_statuses"] == [] and finished[0]["product_name"] == "Mango pickle"
    assert client.get(inbox, headers=other).json() == []
    with factory() as db:
        assert db.query(OrderEvent).count() == 4


def test_customer_cancellation_is_final_and_repeatable(isolated):  # noqa: F811
    client, _ = isolated
    seller = create_vendor(client, "seller")
    order = place(client, listing(client, seller)).json()
    headers = {"X-Order-Token": order["tracking_token"]}
    for _attempt in range(2):
        response = client.post(f"{API}/orders/track/cancel", json={"reason": "Changed my mind"}, headers=headers)
        assert response.json()["status"] == "cancelled"
    assert len(response.json()["updates"]) == 2
    assert [s["status"] for s in response.json()["timeline"]] == ["initiated", "cancelled"]
    assert move(client, seller, order["id"], "confirmed").status_code == 409


def test_order_keeps_its_name_and_price(isolated):  # noqa: F811
    client, _ = isolated
    seller = create_vendor(client, "seller")
    product = listing(client, seller)
    token = place(client, product, quantity=2).json()["tracking_token"]
    client.patch(f"{API}/products/{product}", headers=seller, json={"name": "Lime pickle", "selling_price": 999})
    client.delete(f"{API}/products/{product}", headers=seller)
    data = track(client, token).json()
    assert (data["product_name"], data["total_price"]) == ("Mango pickle", "400.00")


def test_service_enquiry_uses_booking_steps(isolated):  # noqa: F811
    client, _ = isolated
    seller = create_vendor(client, "studio")
    service = listing(client, seller, name="Living room design", kind="service", selling_price="15000")
    goods = listing(client, seller)
    soon = str(date.today() + timedelta(days=10))
    assert place(client, service, quantity=2).status_code == 422
    assert place(client, goods, preferred_date=soon).status_code == 422
    assert place(client, service, preferred_date="2001-01-01").status_code == 422
    enquiry = place(client, service, preferred_date=soon).json()
    message = parse_qs(urlsplit(enquiry["whatsapp_url"]).query)["text"][0]
    assert "Enquiry reference" in message and "Preferred date" in message and "delivery" not in message.lower()
    assert move(client, seller, enquiry["id"], "out_for_delivery").status_code == 409
    row = client.get(f"{API}/orders/vendor?kind=service", headers=seller).json()[0]
    assert {"accepted", "scheduled", "declined"} <= {s["status"] for s in row["next_statuses"]}
    move(client, seller, enquiry["id"], "scheduled", "Site visit Saturday, 4 pm")
    data = track(client, enquiry["tracking_token"]).json()
    assert data["status_label"] == "Scheduled" and data["preferred_date"] == soon
    found = client.get(f"{API}/products?kind=service").json()
    assert [p["id"] for p in found] == [service]


def test_price_category_and_literal_search(isolated):  # noqa: F811
    client, _ = isolated
    seller = create_vendor(client, "seller")
    cheap = listing(client, seller, name="100% cotton saree", category="Sarees", selling_price="900", offer_price="450")
    dear = listing(client, seller, name="Silk saree", category="sarees", selling_price="5000")

    def ids(query):
        return [p["id"] for p in client.get(f"{API}/products?{query}").json()]

    assert ids("max_price=500") == [cheap]
    assert ids("min_price=451") == [dear]
    assert ids("category=SAREES&sort=price_asc") == [cheap, dear]
    assert ids("q=100%25") == [cheap]  # % is text, not a wildcard
    assert ids("q=_") == []
    assert client.get(f"{API}/products?min_price=-1").status_code == 422
    assert client.get(f"{API}/products/categories").json()[0]["count"] == 2


def test_feedback_stays_private_unless_shared(isolated):  # noqa: F811
    client, factory = isolated
    seller, other = create_vendor(client, "seller"), create_vendor(client, "other")
    product = listing(client, seller)
    received = f"{API}/feedback/received"

    def respond(share):
        token = place(client, product).json()["tracking_token"]
        body = {"rating": 4, "ease": 5, "comment": f"share={share}", "share_with_vendor": share}
        return token, client.post(f"{API}/orders/track/feedback", json=body, headers={"X-Order-Token": token})

    token, first = respond(True)
    assert first.status_code == 201 and track(client, token).json()["feedback_sent"]
    again = client.post(f"{API}/orders/track/feedback", json={"rating": 1}, headers={"X-Order-Token": token})
    assert again.status_code == 409
    assert respond(False)[1].status_code == 201
    assert [f["comment"] for f in client.get(received, headers=seller).json()] == ["share=True"]
    assert client.get(received, headers=other).json() == []
    assert client.get(received).status_code == 401
    summary = client.get(f"{API}/vendors/me/summary", headers=seller).json()
    assert summary == {"waiting": 2, "open_orders": 2, "open_enquiries": 0, "feedback_count": 1, "average_rating": 4.0}
    # No public route returns feedback.
    assert "share=True" not in client.get(f"{API}/vendors/shop-seller").text

    assert client.post(f"{API}/feedback", json={"rating": 6}).status_code == 422
    assert client.post(f"{API}/feedback", json={"rating": 3, "comment": "x" * 1001}).status_code == 422
    assert client.post(f"{API}/feedback", json={"rating": 3, "website": "spam.example"}).status_code == 201
    key = {"Idempotency-Key": str(uuid4())}
    for _attempt in range(2):
        assert client.post(f"{API}/feedback", json={"rating": 3}, headers=key).status_code == 201
    foreign = client.post(f"{API}/feedback/vendor", json={"rating": 3, "order_id": 1}, headers=other)
    assert foreign.status_code == 404
    assert client.post(f"{API}/feedback/vendor", json={"rating": 3, "order_id": 1}, headers=seller).status_code == 201
    with factory() as db:
        assert db.query(Feedback).count() == 4


def test_operator_reviews_feedback(isolated):  # noqa: F811
    from scripts.feedback import as_line, find
    from scripts.feedback import listing as rows

    client, factory = isolated
    client.post(f"{API}/feedback", json={"rating": 2, "comment": "Hard to read \x1b[2J नमस्ते"})
    with factory() as db:
        row = rows(db, "new", 10)[0]
        assert "\x1b" not in as_line(row) and "\\u001b" not in as_line(row) and "नमस्ते" in as_line(row)
        with pytest.raises(ValueError):
            find(db, 999)


def test_password_change_and_operator_reset(isolated):  # noqa: F811
    from scripts.vendor_password import reset_password

    client, factory = isolated
    weak = {**registration("weak"), "password": "password123"}
    assert client.post(f"{API}/auth/register/vendor", json=weak).status_code == 422
    elsewhere = create_vendor(client, "owner")
    login = {"email": "owner@example.org", "password": registration("owner")["password"]}
    assert client.post(f"{API}/auth/login", json=login, headers=BROWSER).status_code == 200
    change = {"current_password": "not-this-one", "new_password": "a-better-password"}
    assert client.post(f"{API}/auth/password", json=change, headers=BROWSER).status_code == 403
    change["current_password"] = login["password"]
    assert client.post(f"{API}/auth/password", json=change).status_code == 403  # no browser header
    assert client.post(f"{API}/auth/password", json=change, headers=BROWSER).status_code == 204
    assert client.get(f"{API}/vendors/me").status_code == 200
    assert client.get(f"{API}/vendors/me", headers=elsewhere).status_code == 401
    assert client.post(f"{API}/auth/login", json=login).status_code == 401
    with factory.begin() as db:
        with pytest.raises(ValueError):
            reset_password(db, 1, "wrong-slug")
        temporary = reset_password(db, 1, "shop-owner")
    assert client.post(f"{API}/auth/login", json={**login, "password": temporary}).status_code == 200


def test_repeated_failures_pause_one_account(isolated, monkeypatch):  # noqa: F811
    from apps.backend.app.api.routes import auth
    from apps.backend.app.core.traffic import SlidingWindow

    client, _ = isolated
    monkeypatch.setattr(auth, "_failures", SlidingWindow(3, 900))
    create_vendor(client, "target")
    create_vendor(client, "bystander")
    good = registration("target")["password"]

    def attempt(label, password):
        return client.post(f"{API}/auth/login", json={"email": f"{label}@example.org", "password": password}).status_code

    assert [attempt("target", "wrong-guess") for _ in range(3)] == [401] * 3
    assert attempt("target", good) == 429
    assert attempt("bystander", good) == 200


def test_unexpected_errors_use_the_common_shape(isolated, monkeypatch):  # noqa: F811
    from fastapi.testclient import TestClient

    from apps.backend.app.api.routes import products
    from apps.backend.app.main import app

    def broken(*_args):
        raise RuntimeError("secret detail")

    monkeypatch.setattr(products, "popular_categories", broken)
    response = TestClient(app, raise_server_exceptions=False).get(f"{API}/products/categories")
    assert response.status_code == 500
    assert "secret" not in response.text and response.json()["detail"]


def test_lifecycle_handles_unrecorded_history():
    # Orders from the first release have a status but no recorded steps.
    assert "delivered" in next_statuses("product", "packed", [])
    assert next_statuses("product", "cancelled", ["initiated"]) == []
    states = [s["state"] for s in timeline("product", "out_for_delivery", [])]
    assert states == ["skipped"] * 4 + ["current", "upcoming"]
