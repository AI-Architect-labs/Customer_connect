from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from .fields import Phone


class OrderCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    product_id: int
    customer_name: str = Field(min_length=2, max_length=120)
    customer_phone: Phone
    quantity: int = Field(default=1, ge=1, le=100)
    delivery_address: str | None = Field(None, max_length=1000)
    customer_note: str | None = Field(None, max_length=1000)


class OrderPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vendor_id: int
    product_id: int
    customer_name: str
    customer_phone: str
    quantity: int
    unit_price: Decimal
    total_price: Decimal
    status: str
    delivery_address: str | None
    customer_note: str | None
    created_at: datetime


class OrderCreated(OrderPublic):
    whatsapp_url: str


class OrderStatusUpdate(BaseModel):
    status: str
