from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

from ..services.media import public_image_url
from ..services.slug import shop_url
from .fields import Phone, Timestamp, WebURL


class VendorPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    business_name: str
    business_type: str
    slug: str
    description: str | None
    city: str | None
    locality: str | None
    hero_video_url: str | None
    logo_url: str | None
    created_at: Timestamp

    @field_validator("logo_url", mode="before")
    @classmethod
    def resolve_logo(cls, value):
        return public_image_url(value)


class VendorPrivate(VendorPublic):
    whatsapp_number: str
    contact_phone: str | None

    @computed_field
    @property
    def shop_url(self) -> str | None:
        return shop_url(self.slug)


class VendorUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    business_name: str | None = Field(None, min_length=2, max_length=160)
    business_type: str | None = Field(None, min_length=2, max_length=100)
    whatsapp_number: Phone | None = None
    contact_phone: Phone | None = None
    description: str | None = Field(None, max_length=3000)
    city: str | None = Field(None, max_length=100)
    locality: str | None = Field(None, max_length=160)
    hero_video_url: WebURL | None = None
    logo_url: WebURL | None = None

    @field_validator("business_name", "business_type", "whatsapp_number", mode="before")
    @classmethod
    def required_when_supplied(cls, value):
        if value is None:
            raise ValueError("Field is required")
        return value


class VendorSummary(BaseModel):
    waiting: int
    open_orders: int
    open_enquiries: int
    feedback_count: int
    average_rating: float | None
