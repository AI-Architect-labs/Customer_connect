from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ...models.product import Product
from ...models.vendor import Vendor
from ...schemas.product import ProductPublic
from ...schemas.vendor import VendorPrivate, VendorPublic, VendorUpdate
from ..deps import current_vendor, get_db

router = APIRouter()


@router.get("/brand-board", response_model=list[VendorPublic])
def brand_board(
    db: Session = Depends(get_db),
    q: str | None = Query(None, max_length=180),
    city: str | None = Query(None, max_length=100),
    business_type: str | None = Query(None, max_length=100),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
):
    stmt = select(Vendor).where(Vendor.is_active.is_(True))
    if q:
        stmt = stmt.where(
            or_(
                Vendor.business_name.ilike(f"%{q}%"),
                Vendor.business_type.ilike(f"%{q}%"),
                Vendor.locality.ilike(f"%{q}%"),
            )
        )
    if city:
        stmt = stmt.where(Vendor.city.ilike(f"%{city}%"))
    if business_type:
        stmt = stmt.where(Vendor.business_type.ilike(f"%{business_type}%"))
    stmt = stmt.order_by(Vendor.id.desc()).offset(offset).limit(limit)
    return list(db.scalars(stmt))


@router.get("/me", response_model=VendorPrivate)
def me(vendor: Vendor = Depends(current_vendor)):
    return vendor


@router.patch("/me", response_model=VendorPrivate)
def update_me(
    payload: VendorUpdate,
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(vendor, key, value)
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor


@router.get("/{slug}", response_model=VendorPublic)
def public_vendor(slug: str, db: Session = Depends(get_db)):
    vendor = db.scalar(
        select(Vendor).where(Vendor.slug == slug, Vendor.is_active.is_(True))
    )
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    return vendor


@router.get("/{slug}/products", response_model=list[ProductPublic])
def public_vendor_products(
    slug: str,
    q: str | None = Query(None, max_length=180),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    vendor = db.scalar(
        select(Vendor).where(Vendor.slug == slug, Vendor.is_active.is_(True))
    )
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    stmt = select(Product).where(
        Product.vendor_id == vendor.id, Product.is_active.is_(True)
    )
    if q:
        stmt = stmt.where(
            or_(
                Product.name.icontains(q, autoescape=True),
                Product.category.icontains(q, autoescape=True),
            )
        )
    return list(
        db.scalars(stmt.order_by(Product.id.desc()).offset(offset).limit(limit))
    )
