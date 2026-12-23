from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from ..services.lifecycle import label
from .fields import Phone, Timestamp


class OrderCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    product_id: int
    customer_name: str = Field(min_length=2, max_length=120)
    customer_phone: Phone
    quantity: int = Field(default=1, ge=1, le=100)
    delivery_address: str | None = Field(None, max_length=1000)
    customer_note: str | None = Field(None, max_length=1000)
    preferred_date: date | None = None

    @field_validator("preferred_date")
    @classmethod
    def near_future(cls, value):
        # One day of slack covers customers whose local date trails UTC.
        today = datetime.now(timezone.utc).date()
        if value and not today - timedelta(days=1) <= value <= today + timedelta(days=366):
            raise ValueError("Choose a date within the next year")
        return value


class OrderPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vendor_id: int
    product_id: int
    kind: str
    product_name: str | None
    customer_name: str
    customer_phone: str
    quantity: int
    unit_price: Decimal
    total_price: Decimal
    status: str
    delivery_address: str | None
    customer_note: str | None
    preferred_date: date | None
    created_at: Timestamp


class OrderCreated(OrderPublic):
    whatsapp_url: str
    # Absent when a retry arrives after the store replaced the original link.
    tracking_token: str | None = None


class StatusOption(BaseModel):
    status: str
    label: str

    @classmethod
    def of(cls, status: str):
        return cls(status=status, label=label(status))


class OrderUpdate(BaseModel):
    """One recorded progress change, readable by the customer."""

    status: str
    label: str
    actor: str
    note: str | None
    created_at: Timestamp


class VendorOrder(OrderPublic):
    status_label: str
    next_statuses: list[StatusOption]
    updates: list[OrderUpdate]
    has_tracking_link: bool
    customer_whatsapp_url: str | None


class TimelineStep(BaseModel):
    status: str
    label: str
    state: str
    reached_at: Timestamp | None


class OrderTracking(BaseModel):
    """Customer view. Leaves out contact details in case a link is forwarded."""

    reference: str
    kind: str
    product_name: str | None
    vendor_name: str
    vendor_slug: str | None
    quantity: int
    unit_price: Decimal
    total_price: Decimal
    preferred_date: date | None
    status: str
    status_label: str
    finished: bool
    created_at: Timestamp
    timeline: list[TimelineStep]
    updates: list[OrderUpdate]
    can_cancel: bool
    feedback_sent: bool
    whatsapp_url: str | None


class OrderStatusUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    status: str = Field(max_length=32)
    note: str | None = Field(None, max_length=300)


class CustomerCancellation(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    reason: str | None = Field(None, max_length=300)


class TrackingLink(BaseModel):
    tracking_token: str
