from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...models.order import Order
from ...models.product import Product
from ...models.vendor import Vendor
from ...schemas.order import OrderCreate, OrderCreated, OrderPublic, OrderStatusUpdate
from ...services.whatsapp import build_order_whatsapp_url
from ..deps import current_vendor, get_db

router = APIRouter()
ALLOWED_VENDOR_STATUSES = {"initiated", "confirmed", "packed", "out_for_delivery", "delivered", "cancelled"}


@router.post("", response_model=OrderCreated, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    product = db.scalar(select(Product).where(Product.id == payload.product_id, Product.is_active.is_(True)))
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    vendor = db.scalar(select(Vendor).where(Vendor.id == product.vendor_id, Vendor.is_active.is_(True)))
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    if product.stock_status != "in_stock":
        raise HTTPException(status_code=409, detail="Product is not currently in stock")

    unit_price = product.offer_price or product.selling_price
    order = Order(
        vendor_id=vendor.id,
        product_id=product.id,
        customer_name=payload.customer_name,
        customer_phone=payload.customer_phone,
        quantity=payload.quantity,
        unit_price=unit_price,
        total_price=unit_price * payload.quantity,
        delivery_address=payload.delivery_address,
        customer_note=payload.customer_note,
        status="initiated",
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    whatsapp_url = build_order_whatsapp_url(
        vendor_whatsapp=vendor.whatsapp_number,
        order_id=order.id,
        product_name=product.name,
        customer_name=order.customer_name,
        customer_phone=order.customer_phone,
        quantity=order.quantity,
        total_price=order.total_price,
        delivery_address=order.delivery_address,
        customer_note=order.customer_note,
    )
    return OrderCreated(**OrderPublic.model_validate(order).model_dump(), whatsapp_url=whatsapp_url)


@router.get("/vendor", response_model=list[OrderPublic])
def vendor_orders(vendor: Vendor = Depends(current_vendor), db: Session = Depends(get_db)):
    return list(db.scalars(select(Order).where(Order.vendor_id == vendor.id).order_by(Order.created_at.desc()).limit(200)))


@router.patch("/{order_id}/status", response_model=OrderPublic)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    normalized = payload.status.strip().lower()
    if normalized not in ALLOWED_VENDOR_STATUSES:
        raise HTTPException(status_code=422, detail=f"status must be one of {sorted(ALLOWED_VENDOR_STATUSES)}")
    order = db.scalar(select(Order).where(Order.id == order_id, Order.vendor_id == vendor.id))
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    order.status = normalized
    db.commit()
    db.refresh(order)
    return order
