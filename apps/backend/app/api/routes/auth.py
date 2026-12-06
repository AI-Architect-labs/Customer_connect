from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...core.security import create_access_token, hash_password, verify_password
from ...models.user import User
from ...models.vendor import Vendor
from ...repositories.vendors import slug_exists
from ...schemas.auth import LoginRequest, TokenResponse, VendorRegistration
from ...services.slug import unique_slug
from ..deps import get_db

router = APIRouter()


@router.post("/register/vendor", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_vendor(payload: VendorRegistration, db: Session = Depends(get_db)):
    if db.scalar(select(User.id).where(User.email == payload.email.lower())):
        raise HTTPException(status_code=409, detail="Email is already registered")

    user = User(email=payload.email.lower(), password_hash=hash_password(payload.password), role="vendor")
    db.add(user)
    db.flush()

    requested = payload.requested_slug or payload.business_name
    slug = unique_slug(requested, lambda candidate: slug_exists(db, candidate))
    vendor = Vendor(
        owner_user_id=user.id,
        business_name=payload.business_name,
        business_type=payload.business_type,
        slug=slug,
        whatsapp_number=payload.whatsapp_number,
        contact_phone=payload.contact_phone,
        description=payload.description,
        city=payload.city,
        locality=payload.locality,
    )
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return TokenResponse(access_token=create_access_token(str(user.id)), vendor_id=vendor.id, vendor_slug=vendor.slug)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    vendor = db.scalar(select(Vendor).where(Vendor.owner_user_id == user.id, Vendor.is_active.is_(True)))
    if not vendor:
        raise HTTPException(status_code=403, detail="Vendor profile is not active")
    return TokenResponse(access_token=create_access_token(str(user.id)), vendor_id=vendor.id, vendor_slug=vendor.slug)
