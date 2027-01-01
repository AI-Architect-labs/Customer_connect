from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ...models import Feedback, Order, Product, Vendor
from ...schemas.product import ProductPublic
from ...schemas.vendor import VendorPrivate, VendorPublic, VendorSummary, VendorUpdate
from ...services.lifecycle import FINISHED, STEPS
from ...services.media import MAX_BYTES, commit_image, save_image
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
                Vendor.business_name.icontains(q, autoescape=True),
                Vendor.business_type.icontains(q, autoescape=True),
                Vendor.locality.icontains(q, autoescape=True),
            )
        )
    if city:
        stmt = stmt.where(Vendor.city.icontains(city, autoescape=True))
    if business_type:
        stmt = stmt.where(
            Vendor.business_type.icontains(business_type, autoescape=True)
        )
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


@router.post("/me/logo", response_model=VendorPrivate)
def upload_logo(
    image: UploadFile = File(...),
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    destination, vendor.logo_url = save_image(
        db, image.file.read(MAX_BYTES + 1), image.content_type, vendor.id
    )
    commit_image(db, destination)
    db.refresh(vendor)
    return vendor


@router.get("/me/summary", response_model=VendorSummary)
def summary(vendor: Vendor = Depends(current_vendor), db: Session = Depends(get_db)):
    open_rows = db.execute(
        select(Order.kind, Order.status, func.count())
        .where(Order.vendor_id == vendor.id, Order.status.not_in(FINISHED))
        .group_by(Order.kind, Order.status)
    ).all()
    count, average = db.execute(
        select(func.count(), func.avg(Feedback.rating)).where(
            Feedback.vendor_id == vendor.id, Feedback.shared_with_vendor.is_(True)
        )
    ).one()
    starts = {steps[0] for steps in STEPS.values()}
    return VendorSummary(
        waiting=sum(n for _, status, n in open_rows if status in starts),
        open_orders=sum(n for kind, _, n in open_rows if kind == "product"),
        open_enquiries=sum(n for kind, _, n in open_rows if kind == "service"),
        feedback_count=count,
        average_rating=round(float(average), 1) if average is not None else None,
    )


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
