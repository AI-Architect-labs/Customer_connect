from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ...models import Feedback, Order, OrderEvent, Product, Vendor
from ...schemas.feedback import FeedbackReceipt, OrderFeedbackCreate
from ...schemas.order import (
    CustomerCancellation,
    OrderCreate,
    OrderCreated,
    OrderPublic,
    OrderStatusUpdate,
    OrderTracking,
    OrderUpdate,
    StatusOption,
    TrackingLink,
    VendorOrder,
)
from ...services import lifecycle, tracking
from ...services.media import handoff_image_url
from ...services.whatsapp import build_order_whatsapp_url, chat_url
from ..deps import current_vendor, get_db
from .feedback import store

router = APIRouter()


def receipt(
    order: Order, product: Product, vendor: Vendor, token: str | None
) -> OrderCreated:
    try:
        link = build_order_whatsapp_url(
            vendor_whatsapp=vendor.whatsapp_number,
            order_id=order.id,
            product_name=order.product_name or product.name,
            customer_name=order.customer_name,
            customer_phone=order.customer_phone,
            quantity=order.quantity,
            total_price=order.total_price,
            delivery_address=order.delivery_address,
            customer_note=order.customer_note,
            image_url=handoff_image_url(product.image_url),
            kind=order.kind,
            preferred_date=order.preferred_date,
        )
    except ValueError:
        raise HTTPException(
            409, "This store must update its WhatsApp contact before receiving orders"
        ) from None
    return OrderCreated(
        **OrderPublic.model_validate(order).model_dump(),
        whatsapp_url=link,
        tracking_token=token,
    )


def existing_receipt(
    db: Session, key: str, token: str, payload: OrderCreate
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
    current = order.tracking_digest == tracking.digest(token)
    return receipt(order, product, vendor, token if current else None)


@router.post("", response_model=OrderCreated, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: OrderCreate,
    idempotency_key: UUID | None = Header(None),
    db: Session = Depends(get_db),
):
    if idempotency_key and idempotency_key.version != 4:
        raise HTTPException(422, "Idempotency-Key must be a random UUID version 4")
    key = sha256(idempotency_key.bytes).hexdigest() if idempotency_key else None
    token = tracking.new_token(idempotency_key)
    if key:
        previous = existing_receipt(db, key, token, payload)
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
    if product.kind == "service" and payload.quantity != 1:
        raise HTTPException(422, "Send one enquiry per service")
    if product.kind != "service" and payload.preferred_date:
        raise HTTPException(422, "A preferred date applies to services only")

    unit_price = product.offer_price or product.selling_price
    total = unit_price * payload.quantity
    if total > Decimal("9999999999.99"):
        raise HTTPException(422, "Order total exceeds the supported range")
    order = Order(
        vendor_id=vendor.id,
        **payload.model_dump(),
        kind=product.kind,
        product_name=product.name,
        unit_price=unit_price,
        total_price=total,
        status=lifecycle.first_status(product.kind),
        request_key=key,
        tracking_digest=tracking.digest(token),
    )
    try:
        db.add(order)
        db.flush()
        db.add(OrderEvent(order_id=order.id, status=order.status, actor="customer"))
        db.flush()
        result = receipt(order, product, vendor, token)
        db.commit()
        return result
    except IntegrityError:
        db.rollback()
        if key:
            previous = existing_receipt(db, key, token, payload)
            if previous:
                return previous
        raise


# Customer tracking. The token travels in a header so it stays out of URLs and access logs.


def tracked_order(
    x_order_token: str = Header(max_length=128), db: Session = Depends(get_db)
) -> Order:
    order = None
    if tracking.TOKEN.fullmatch(x_order_token):
        order = db.scalar(
            select(Order).where(Order.tracking_digest == tracking.digest(x_order_token))
        )
    if not order:
        raise HTTPException(404, "This tracking link is not valid or was replaced")
    return order


def order_events(db: Session, order_id: int) -> list[OrderEvent]:
    return list(
        db.scalars(
            select(OrderEvent)
            .where(OrderEvent.order_id == order_id)
            .order_by(OrderEvent.id)
        )
    )


def as_updates(events: list[OrderEvent]) -> list[OrderUpdate]:
    return [
        OrderUpdate(
            status=e.status,
            label=lifecycle.label(e.status),
            actor=e.actor,
            note=e.note,
            created_at=e.created_at,
        )
        for e in events
    ]


def feedback_key(order_id: int) -> str:
    # One customer response per order, enforced by the unique request key.
    return sha256(f"order-feedback:{order_id}".encode()).hexdigest()


def tracking_view(db: Session, order: Order) -> OrderTracking:
    events = order_events(db, order.id)
    vendor = db.get(Vendor, order.vendor_id)
    reference = f"CC-{order.id}"
    chat = None
    if vendor.is_active:
        try:
            chat = chat_url(
                vendor.whatsapp_number,
                f"Hello, I have a question about {reference} "
                f"({order.product_name}) on Customer Connect.",
            )
        except ValueError:
            pass
    return OrderTracking(
        reference=reference,
        kind=order.kind,
        product_name=order.product_name,
        vendor_name=vendor.business_name,
        vendor_slug=vendor.slug if vendor.is_active else None,
        quantity=order.quantity,
        unit_price=order.unit_price,
        total_price=order.total_price,
        preferred_date=order.preferred_date,
        status=order.status,
        status_label=lifecycle.label(order.status),
        finished=order.status in lifecycle.FINISHED,
        created_at=order.created_at,
        timeline=lifecycle.timeline(order.kind, order.status, events),
        updates=as_updates(events),
        can_cancel=lifecycle.is_open_to_customer_cancellation(order.kind, order.status),
        feedback_sent=db.scalar(
            select(Feedback.id).where(Feedback.request_key == feedback_key(order.id))
        )
        is not None,
        whatsapp_url=chat,
    )


@router.get("/track", response_model=OrderTracking)
def track_order(order: Order = Depends(tracked_order), db: Session = Depends(get_db)):
    return tracking_view(db, order)


@router.post("/track/cancel", response_model=OrderTracking)
def cancel_order(
    payload: CustomerCancellation,
    order: Order = Depends(tracked_order),
    db: Session = Depends(get_db),
):
    db.refresh(order, with_for_update=True)
    if order.status == "cancelled":
        return tracking_view(db, order)
    if not lifecycle.is_open_to_customer_cancellation(order.kind, order.status):
        raise HTTPException(
            409,
            "The store has already responded. Message them on WhatsApp to change this.",
        )
    order.status = "cancelled"
    db.add(
        OrderEvent(
            order_id=order.id,
            status="cancelled",
            actor="customer",
            note=payload.reason or None,
        )
    )
    db.commit()
    return tracking_view(db, order)


@router.post(
    "/track/feedback",
    response_model=FeedbackReceipt,
    status_code=status.HTTP_201_CREATED,
)
def order_feedback(
    payload: OrderFeedbackCreate,
    order: Order = Depends(tracked_order),
    db: Session = Depends(get_db),
):
    saved = store(
        db,
        payload,
        feedback_key(order.id),
        audience="customer",
        vendor_id=order.vendor_id,
        order_id=order.id,
        shared_with_vendor=payload.share_with_vendor,
    )
    if not saved:
        raise HTTPException(409, "Feedback for this order was already received")
    return FeedbackReceipt()


# Vendor inbox


def vendor_view(order: Order, events: list[OrderEvent], vendor: Vendor) -> VendorOrder:
    try:
        chat = chat_url(
            order.customer_phone,
            f"Hello {order.customer_name}, this is {vendor.business_name} about "
            f"CC-{order.id} ({order.product_name}) on Customer Connect.",
        )
    except ValueError:
        chat = None
    history = [e.status for e in events]
    return VendorOrder(
        **OrderPublic.model_validate(order).model_dump(),
        status_label=lifecycle.label(order.status),
        next_statuses=[
            StatusOption.of(s)
            for s in lifecycle.next_statuses(order.kind, order.status, history)
        ],
        updates=as_updates(events),
        has_tracking_link=order.tracking_digest is not None,
        customer_whatsapp_url=chat,
    )


def owned_order(db: Session, order_id: int, vendor: Vendor) -> Order:
    order = db.scalar(
        select(Order)
        .where(Order.id == order_id, Order.vendor_id == vendor.id)
        .with_for_update()
    )
    if not order:
        raise HTTPException(404, "Order not found")
    return order


@router.get("/vendor", response_model=list[VendorOrder])
def vendor_orders(
    state: Literal["open", "finished"] | None = None,
    kind: Literal["product", "service"] | None = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    stmt = select(Order).where(Order.vendor_id == vendor.id)
    if state == "open":
        stmt = stmt.where(Order.status.not_in(lifecycle.FINISHED))
    if state == "finished":
        stmt = stmt.where(Order.status.in_(lifecycle.FINISHED))
    if kind:
        stmt = stmt.where(Order.kind == kind)
    orders = list(
        db.scalars(stmt.order_by(Order.id.desc()).offset(offset).limit(limit))
    )
    events = defaultdict(list)
    for event in db.scalars(
        select(OrderEvent)
        .where(OrderEvent.order_id.in_([o.id for o in orders]))
        .order_by(OrderEvent.id)
    ):
        events[event.order_id].append(event)
    return [vendor_view(order, events[order.id], vendor) for order in orders]


@router.patch("/{order_id}/status", response_model=VendorOrder)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    requested = payload.status.lower()
    order = owned_order(db, order_id, vendor)
    events = order_events(db, order.id)
    allowed = lifecycle.next_statuses(
        order.kind, order.status, [e.status for e in events]
    )
    if requested not in lifecycle.LABELS:
        raise HTTPException(422, "Unknown status")
    if requested != order.status and requested not in allowed:
        raise HTTPException(
            409,
            f"This is now “{lifecycle.label(order.status)}” and cannot change to "
            f"“{lifecycle.label(requested)}”. Refresh to see the latest progress.",
        )
    # Repeating the current status is a harmless retry unless it carries a new note.
    if requested != order.status or payload.note:
        order.status = requested
        db.add(
            OrderEvent(
                order_id=order.id,
                status=requested,
                actor="vendor",
                note=payload.note or None,
            )
        )
        db.commit()
        events = order_events(db, order.id)
    return vendor_view(order, events, vendor)


@router.post("/{order_id}/tracking-link", response_model=TrackingLink)
def replace_tracking_link(
    order_id: int,
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    """Issue a link for an earlier order or a customer who lost theirs. Old links stop working."""
    order = owned_order(db, order_id, vendor)
    token = tracking.new_token()
    order.tracking_digest = tracking.digest(token)
    db.commit()
    return TrackingLink(tracking_token=token)
