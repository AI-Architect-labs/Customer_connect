from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from ..services.media import public_image_url
from .fields import Timestamp, WebURL

Stock = Literal["in_stock", "out_of_stock"]
Kind = Literal["product", "service"]


class ProductCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    kind: Kind = "product"
    name: str = Field(min_length=2, max_length=180)
    category: str | None = Field(default=None, max_length=100)
    description: str | None = Field(None, max_length=5000)
    original_price: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    market_price: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    selling_price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    offer_price: Decimal | None = Field(
        default=None, gt=0, max_digits=12, decimal_places=2
    )
    image_url: WebURL | None = None
    stock_status: Stock = "in_stock"

    @model_validator(mode="after")
    def offer_not_above_selling(self):
        if self.offer_price is not None and self.offer_price > self.selling_price:
            raise ValueError("offer_price cannot be greater than selling_price")
        return self


class ProductUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    kind: Kind | None = None
    name: str | None = Field(None, min_length=2, max_length=180)
    category: str | None = Field(None, max_length=100)
    description: str | None = Field(None, max_length=5000)
    original_price: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    market_price: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    selling_price: Decimal | None = Field(
        default=None, gt=0, max_digits=12, decimal_places=2
    )
    offer_price: Decimal | None = Field(
        default=None, gt=0, max_digits=12, decimal_places=2
    )
    image_url: WebURL | None = None
    stock_status: Stock | None = None
    is_active: bool | None = None

    @field_validator(
        "kind", "name", "selling_price", "stock_status", "is_active", mode="before"
    )
    @classmethod
    def required_when_supplied(cls, value):
        if value is None:
            raise ValueError("Field is required")
        return value


class ProductPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vendor_id: int
    kind: str
    name: str
    category: str | None
    description: str | None
    original_price: Decimal | None
    market_price: Decimal | None
    selling_price: Decimal
    offer_price: Decimal | None
    image_url: str | None
    stock_status: str
    created_at: Timestamp

    @field_validator("image_url", mode="before")
    @classmethod
    def resolve_image(cls, value):
        return public_image_url(value)


class CategoryCount(BaseModel):
    category: str
    count: int


class MarketplaceProduct(ProductPublic):
    vendor_name: str
    vendor_slug: str
    vendor_city: str | None
    vendor_locality: str | None
