from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    category: str | None = Field(default=None, max_length=100)
    description: str | None = None
    original_price: Decimal | None = Field(default=None, ge=0)
    market_price: Decimal | None = Field(default=None, ge=0)
    selling_price: Decimal = Field(gt=0)
    offer_price: Decimal | None = Field(default=None, gt=0)
    image_url: str | None = Field(default=None, max_length=500)
    stock_status: str = "in_stock"

    @model_validator(mode="after")
    def offer_not_above_selling(self):
        if self.offer_price is not None and self.offer_price > self.selling_price:
            raise ValueError("offer_price cannot be greater than selling_price")
        return self


class ProductUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    description: str | None = None
    original_price: Decimal | None = Field(default=None, ge=0)
    market_price: Decimal | None = Field(default=None, ge=0)
    selling_price: Decimal | None = Field(default=None, gt=0)
    offer_price: Decimal | None = Field(default=None, gt=0)
    image_url: str | None = None
    stock_status: str | None = None
    is_active: bool | None = None


class ProductPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vendor_id: int
    name: str
    category: str | None
    description: str | None
    original_price: Decimal | None
    market_price: Decimal | None
    selling_price: Decimal
    offer_price: Decimal | None
    image_url: str | None
    stock_status: str
    created_at: datetime


class MarketplaceProduct(ProductPublic):
    vendor_name: str
    vendor_slug: str
    vendor_city: str | None
    vendor_locality: str | None
