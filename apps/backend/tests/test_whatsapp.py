from decimal import Decimal

from apps.backend.app.services.whatsapp import build_order_whatsapp_url


def test_whatsapp_url_contains_order_reference():
    url = build_order_whatsapp_url(
        vendor_whatsapp="+919876543210",
        order_id=42,
        product_name="Homemade Pickle",
        customer_name="Test Customer",
        customer_phone="9876500000",
        quantity=2,
        total_price=Decimal("500.00"),
        delivery_address=None,
        customer_note=None,
    )
    assert url.startswith("https://wa.me/919876543210?text=")
    assert "CC-42" in url
