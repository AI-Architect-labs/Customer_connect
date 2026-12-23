import re
from datetime import date
from decimal import Decimal
from urllib.parse import quote

from ..core.config import settings


def normalize_phone(raw: str) -> str:
    """Return a WhatsApp-compatible E.164-like digit string without the plus sign.

    For the default India region, a local 10-digit mobile number is prefixed with 91.
    International numbers should be supplied with their country code (preferably +CC...).
    This deliberately avoids a heavy phone-number dependency for the MVP.
    """
    stripped = raw.strip()
    if not re.fullmatch(r"\+?[0-9 ()-]+", stripped):
        raise ValueError("Enter a valid phone number")
    digits = re.sub(r"\D", "", stripped)
    if stripped.startswith("+"):
        normalized = digits
    elif settings.default_phone_region.upper() == "IN" and len(digits) == 10:
        normalized = "91" + digits
    else:
        normalized = digits
    if not 10 <= len(normalized) <= 15:
        raise ValueError("Invalid WhatsApp phone number")
    return normalized


def chat_url(phone: str, text: str) -> str:
    return f"https://wa.me/{normalize_phone(phone)}?text={quote(text)}"


def build_order_whatsapp_url(
    *,
    vendor_whatsapp: str,
    order_id: int,
    product_name: str,
    customer_name: str,
    customer_phone: str,
    quantity: int,
    total_price: Decimal,
    delivery_address: str | None,
    customer_note: str | None,
    image_url: str | None = None,
    kind: str = "product",
    preferred_date: date | None = None,
) -> str:
    service = kind == "service"
    if service:
        lines = [
            "Hello, I would like to enquire about a service on Customer Connect.",
            f"Enquiry reference: CC-{order_id}",
            f"Service: {product_name}",
            f"Listed starting price: ₹{total_price}",
        ]
        if preferred_date:
            lines.append(f"Preferred date: {preferred_date:%d %b %Y}")
    else:
        lines = [
            "Hello, I want to place an order through Customer Connect.",
            f"Order reference: CC-{order_id}",
            f"Product: {product_name}",
            f"Quantity: {quantity}",
            f"Estimated total: ₹{total_price}",
        ]
    lines += [f"Customer: {customer_name}", f"Customer phone: {customer_phone}"]
    if image_url:
        lines.append(f"{'Service' if service else 'Product'} image: {image_url}")
    if delivery_address:
        lines.append(
            f"{'Location' if service else 'Delivery address'}: {delivery_address}"
        )
    elif not service:
        lines.append("Please ask me for my delivery address in WhatsApp.")
    if customer_note:
        lines.append(f"Note: {customer_note}")
    lines.append(
        "Please confirm your availability, scope and final price here."
        if service
        else "Please confirm availability, delivery method and payment details here."
    )
    return chat_url(vendor_whatsapp, chr(10).join(lines))
