from hashlib import sha256
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ...models import Feedback, Order, Vendor
from ...schemas.feedback import (
    FeedbackCreate,
    FeedbackReceipt,
    SharedFeedback,
    VendorFeedbackCreate,
)
from ..deps import current_vendor, get_db

router = APIRouter()
CONTENT = {"rating", "ease", "topic", "problem", "suggestion", "comment"}


def store(db: Session, payload: FeedbackCreate, key: str | None, **context) -> bool:
    """Save one submission. Returns False when this key was already used."""
    if payload.website:
        return True  # Honeypot: report success so automated senders learn nothing.
    if key and db.scalar(select(Feedback.id).where(Feedback.request_key == key)):
        return False
    db.add(Feedback(**payload.model_dump(include=CONTENT), request_key=key, **context))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        if key and db.scalar(select(Feedback.id).where(Feedback.request_key == key)):
            return False
        raise
    return True


def retry_key(scope: str, value: UUID | None) -> str | None:
    return sha256(f"{scope}:{value}".encode()).hexdigest() if value else None


@router.post("", response_model=FeedbackReceipt, status_code=status.HTTP_201_CREATED)
def visitor_feedback(
    payload: FeedbackCreate,
    idempotency_key: UUID | None = Header(None),
    db: Session = Depends(get_db),
):
    store(db, payload, retry_key("visitor", idempotency_key), audience="customer")
    return FeedbackReceipt()


@router.post(
    "/vendor", response_model=FeedbackReceipt, status_code=status.HTTP_201_CREATED
)
def vendor_feedback(
    payload: VendorFeedbackCreate,
    idempotency_key: UUID | None = Header(None),
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    if payload.order_id is not None and not db.scalar(
        select(Order.id).where(
            Order.id == payload.order_id, Order.vendor_id == vendor.id
        )
    ):
        raise HTTPException(404, "Order not found")
    store(
        db,
        payload,
        retry_key(f"vendor-{vendor.id}", idempotency_key),
        audience="vendor",
        vendor_id=vendor.id,
        order_id=payload.order_id,
    )
    return FeedbackReceipt()


@router.get("/received", response_model=list[SharedFeedback])
def received_feedback(
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    return list(
        db.scalars(
            select(Feedback)
            .where(
                Feedback.vendor_id == vendor.id, Feedback.shared_with_vendor.is_(True)
            )
            .order_by(Feedback.id.desc())
            .offset(offset)
            .limit(limit)
        )
    )
