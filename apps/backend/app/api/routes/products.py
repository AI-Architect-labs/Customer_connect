from decimal import Decimal
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...core.config import settings
from ...models.product import Product
from ...models.vendor import Vendor
from ...repositories.products import marketplace_search
from ...schemas.product import MarketplaceProduct, ProductCreate, ProductPublic, ProductUpdate
from ..deps import current_vendor, get_db

router = APIRouter()


def _marketplace_row(product: Product, vendor: Vendor) -> MarketplaceProduct:
    return MarketplaceProduct(
        **ProductPublic.model_validate(product).model_dump(),
        vendor_name=vendor.business_name,
        vendor_slug=vendor.slug,
        vendor_city=vendor.city,
        vendor_locality=vendor.locality,
    )


@router.get("", response_model=list[MarketplaceProduct])
def search_products(
    q: str | None = None,
    city: str | None = None,
    business_type: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return [_marketplace_row(product, vendor) for product, vendor in marketplace_search(db, q, city, business_type, limit)]


@router.get("/vendor/mine", response_model=list[ProductPublic])
def vendor_products(vendor: Vendor = Depends(current_vendor), db: Session = Depends(get_db)):
    return list(
        db.scalars(
            select(Product)
            .where(Product.vendor_id == vendor.id, Product.is_active.is_(True))
            .order_by(Product.created_at.desc())
        )
    )


@router.post("", response_model=ProductPublic, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, vendor: Vendor = Depends(current_vendor), db: Session = Depends(get_db)):
    product = Product(vendor_id=vendor.id, **payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product




@router.post("/{product_id}/image", response_model=ProductPublic)
async def upload_product_image(
    product_id: int,
    image: UploadFile = File(...),
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    product = db.scalar(select(Product).where(Product.id == product_id, Product.vendor_id == vendor.id))
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    allowed = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
    extension = allowed.get(image.content_type or "")
    if not extension:
        raise HTTPException(status_code=415, detail="Only JPEG, PNG and WebP images are supported")
    content = await image.read(5 * 1024 * 1024 + 1)
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image must be 5 MB or smaller")
    relative_dir = Path("products") / str(vendor.id)
    destination_dir = Path(settings.media_root) / relative_dir
    destination_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{extension}"
    (destination_dir / filename).write_bytes(content)
    media_path = f"/media/{relative_dir.as_posix()}/{filename}"
    product.image_url = f"{settings.public_api_origin.rstrip('/')}{media_path}"
    db.commit()
    db.refresh(product)
    return product


@router.patch("/{product_id}", response_model=ProductPublic)
def update_product(product_id: int, payload: ProductUpdate, vendor: Vendor = Depends(current_vendor), db: Session = Depends(get_db)):
    product = db.scalar(select(Product).where(Product.id == product_id, Product.vendor_id == vendor.id))
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    changes = payload.model_dump(exclude_unset=True)
    next_selling = changes.get("selling_price", product.selling_price)
    next_offer = changes.get("offer_price", product.offer_price)
    if next_offer is not None and Decimal(next_offer) > Decimal(next_selling):
        raise HTTPException(status_code=422, detail="offer_price cannot be greater than selling_price")
    for key, value in changes.items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, vendor: Vendor = Depends(current_vendor), db: Session = Depends(get_db)):
    product = db.scalar(select(Product).where(Product.id == product_id, Product.vendor_id == vendor.id))
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product.is_active = False
    db.commit()
