from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .fields import Phone, WebURL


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
    created_at: datetime


class VendorPrivate(VendorPublic):
    whatsapp_number: str
    contact_phone: str | None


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
