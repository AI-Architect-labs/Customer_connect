from decimal import Decimal
from hashlib import sha256
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ...models.order import Order
from ...models.product import Product
from ...models.vendor import Vendor
from ...schemas.order import OrderCreate, OrderCreated, OrderPublic, OrderStatusUpdate
from ...services.media import handoff_image_url
from ...services.whatsapp import build_order_whatsapp_url
from ..deps import current_vendor, get_db

router = APIRouter()
ALLOWED_VENDOR_STATUSES = {
    "initiated",
    "confirmed",
    "packed",
    "out_for_delivery",
    "delivered",
    "cancelled",
}


def receipt(order: Order, product: Product, vendor: Vendor) -> OrderCreated:
    try:
        link = build_order_whatsapp_url(
            vendor_whatsapp=vendor.whatsapp_number,
            order_id=order.id,
            product_name=product.name,
            customer_name=order.customer_name,
            customer_phone=order.customer_phone,
            quantity=order.quantity,
            total_price=order.total_price,
            delivery_address=order.delivery_address,
            customer_note=order.customer_note,
            image_url=handoff_image_url(product.image_url),
        )
    except ValueError:
        raise HTTPException(
            409, "This store must update its WhatsApp contact before receiving orders"
        ) from None
    return OrderCreated(
        **OrderPublic.model_validate(order).model_dump(), whatsapp_url=link
    )


def existing_receipt(
    db: Session, key: str, payload: OrderCreate
) -> OrderCreated | None:
    row = db.execute(
        select(Order, Product, Vendor)
        .join(Product, Product.id == Order.product_id)
        .join(Vendor, Vendor.id == Order.vendor_id)
        .where(Order.request_key == key)
    ).first()
    if not row:
        return None
    order, product, vendor = row
    if any(
        getattr(order, field) != value for field, value in payload.model_dump().items()
    ):
        raise HTTPException(409, "This request key belongs to different order details")
    return receipt(order, product, vendor)


@router.post("", response_model=OrderCreated, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: OrderCreate,
    idempotency_key: UUID | None = Header(None),
    db: Session = Depends(get_db),
):
    key = None
    if idempotency_key:
        if idempotency_key.version != 4:
            raise HTTPException(422, "Idempotency-Key must be a random UUID version 4")
        key = sha256(idempotency_key.bytes).hexdigest()
        previous = existing_receipt(db, key, payload)
        if previous:
            return previous
    row = db.execute(
        select(Product, Vendor)
        .join(Vendor, Vendor.id == Product.vendor_id)
        .where(
            Product.id == payload.product_id,
            Product.is_active.is_(True),
            Vendor.is_active.is_(True),
        )
        .with_for_update()
    ).first()
    if not row:
        raise HTTPException(404, "Product not found")
    product, vendor = row
    if product.stock_status != "in_stock":
        raise HTTPException(409, "Product is not currently in stock")

    unit_price = product.offer_price or product.selling_price
    total = unit_price * payload.quantity
    if total > Decimal("9999999999.99"):
        raise HTTPException(422, "Order total exceeds the supported range")
    order = Order(
        vendor_id=vendor.id,
        **payload.model_dump(),
        unit_price=unit_price,
        total_price=total,
        status="initiated",
        request_key=key,
    )
    try:
        db.add(order)
        db.flush()
        result = receipt(order, product, vendor)
        db.commit()
        return result
    except IntegrityError:
        db.rollback()
        if key:
            previous = existing_receipt(db, key, payload)
            if previous:
                return previous
        raise


@router.get("/vendor", response_model=list[OrderPublic])
def vendor_orders(
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    return list(
        db.scalars(
            select(Order)
            .where(Order.vendor_id == vendor.id)
            .order_by(Order.id.desc())
            .offset(offset)
            .limit(limit)
        )
    )


@router.patch("/{order_id}/status", response_model=OrderPublic)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    normalized = payload.status.strip().lower()
    if normalized not in ALLOWED_VENDOR_STATUSES:
        raise HTTPException(
            422, f"status must be one of {sorted(ALLOWED_VENDOR_STATUSES)}"
        )
    order = db.scalar(
        select(Order).where(Order.id == order_id, Order.vendor_id == vendor.id)
    )
    if not order:
        raise HTTPException(404, "Order not found")
    order.status = normalized
    db.commit()
    db.refresh(order)
    return order
