from datetime import datetime

from pydantic import BaseModel, ConfigDict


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


class VendorUpdate(BaseModel):
    business_name: str | None = None
    business_type: str | None = None
    whatsapp_number: str | None = None
    contact_phone: str | None = None
    description: str | None = None
    city: str | None = None
    locality: str | None = None
    hero_video_url: str | None = None
    logo_url: str | None = None
