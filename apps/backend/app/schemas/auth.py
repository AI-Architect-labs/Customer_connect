from pydantic import BaseModel, EmailStr, Field, field_validator

from .fields import NewPassword, Phone


class VendorRegistration(BaseModel):
    email: EmailStr
    password: NewPassword
    business_name: str = Field(min_length=2, max_length=160)
    business_type: str = Field(min_length=2, max_length=100)
    requested_slug: str | None = Field(default=None, max_length=160)
    whatsapp_number: Phone
    contact_phone: Phone | None = None
    description: str | None = Field(None, max_length=3000)
    city: str | None = Field(default=None, max_length=100)
    locality: str | None = Field(default=None, max_length=160)

    @field_validator(
        "business_name",
        "business_type",
        "city",
        "locality",
        "requested_slug",
        mode="before",
    )
    @classmethod
    def tidy_business_fields(cls, value):
        return value.strip() if isinstance(value, str) else value


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class PasswordChange(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: NewPassword


class TokenResponse(BaseModel):
    access_token: str | None = None
    token_type: str = "bearer"
    vendor_id: int
    vendor_slug: str
