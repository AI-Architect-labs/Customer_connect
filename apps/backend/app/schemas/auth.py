from pydantic import BaseModel, EmailStr, Field


class VendorRegistration(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    business_name: str = Field(min_length=2, max_length=160)
    business_type: str = Field(min_length=2, max_length=100)
    requested_slug: str | None = Field(default=None, max_length=160)
    whatsapp_number: str = Field(min_length=8, max_length=32)
    contact_phone: str | None = Field(default=None, max_length=32)
    description: str | None = None
    city: str | None = Field(default=None, max_length=100)
    locality: str | None = Field(default=None, max_length=160)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    vendor_id: int
    vendor_slug: str
