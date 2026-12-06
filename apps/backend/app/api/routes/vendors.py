from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...models.product import Product
from ...models.vendor import Vendor
from ...schemas.product import ProductPublic
from ...schemas.vendor import VendorPublic, VendorUpdate
from ..deps import current_vendor, get_db

router = APIRouter()


@router.get("/brand-board", response_model=list[VendorPublic])
def brand_board(db: Session = Depends(get_db), city: str | None = None, business_type: str | None = None):
    stmt = select(Vendor).where(Vendor.is_active.is_(True))
    if city:
        stmt = stmt.where(Vendor.city.ilike(f"%{city}%"))
    if business_type:
        stmt = stmt.where(Vendor.business_type.ilike(f"%{business_type}%"))
    stmt = stmt.order_by(Vendor.created_at.desc()).limit(100)
    return list(db.scalars(stmt))


@router.get("/me", response_model=VendorPublic)
def me(vendor: Vendor = Depends(current_vendor)):
    return vendor


@router.patch("/me", response_model=VendorPublic)
def update_me(payload: VendorUpdate, vendor: Vendor = Depends(current_vendor), db: Session = Depends(get_db)):
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(vendor, key, value)
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor


@router.get("/{slug}", response_model=VendorPublic)
def public_vendor(slug: str, db: Session = Depends(get_db)):
    vendor = db.scalar(select(Vendor).where(Vendor.slug == slug, Vendor.is_active.is_(True)))
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    return vendor


@router.get("/{slug}/products", response_model=list[ProductPublic])
def public_vendor_products(slug: str, db: Session = Depends(get_db)):
    vendor = db.scalar(select(Vendor).where(Vendor.slug == slug, Vendor.is_active.is_(True)))
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    return list(db.scalars(select(Product).where(Product.vendor_id == vendor.id, Product.is_active.is_(True)).order_by(Product.created_at.desc())))
