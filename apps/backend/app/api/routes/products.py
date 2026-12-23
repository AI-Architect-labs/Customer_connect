from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ...models.product import Product
from ...models.vendor import Vendor
from ...repositories.products import marketplace_search, popular_categories
from ...schemas.product import (
    CategoryCount,
    MarketplaceProduct,
    ProductCreate,
    ProductPublic,
    ProductUpdate,
)
from ...services.media import MAX_BYTES, save_image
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
    q: str | None = Query(None, max_length=180),
    city: str | None = Query(None, max_length=100),
    business_type: str | None = Query(None, max_length=100),
    stock_status: Literal["in_stock", "out_of_stock"] | None = None,
    kind: Literal["product", "service"] | None = None,
    category: str | None = Query(None, max_length=100),
    min_price: Decimal | None = Query(None, ge=0, max_digits=12, decimal_places=2),
    max_price: Decimal | None = Query(None, ge=0, max_digits=12, decimal_places=2),
    sort: Literal["newest", "price_asc", "price_desc"] = "newest",
    offset: int = Query(0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return [
        _marketplace_row(product, vendor)
        for product, vendor in marketplace_search(
            db,
            q,
            city,
            business_type,
            limit,
            offset,
            sort,
            stock_status,
            kind,
            category,
            min_price,
            max_price,
        )
    ]


@router.get("/categories", response_model=list[CategoryCount])
def categories(db: Session = Depends(get_db)):
    return [CategoryCount(category=name, count=n) for name, n in popular_categories(db)]


@router.get("/vendor/mine", response_model=list[ProductPublic])
def vendor_products(
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    return list(
        db.scalars(
            select(Product)
            .where(Product.vendor_id == vendor.id, Product.is_active.is_(True))
            .order_by(Product.id.desc())
            .offset(offset)
            .limit(limit)
        )
    )


@router.post("", response_model=ProductPublic, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    product = Product(vendor_id=vendor.id, **payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.post("/{product_id}/image", response_model=ProductPublic)
def upload_product_image(
    product_id: int,
    image: UploadFile = File(...),
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    product = db.scalar(
        select(Product)
        .where(
            Product.id == product_id,
            Product.vendor_id == vendor.id,
            Product.is_active.is_(True),
        )
        .with_for_update()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    destination, product.image_url = save_image(
        db, image.file.read(MAX_BYTES + 1), image.content_type, vendor.id
    )
    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        if destination:
            destination.unlink(missing_ok=True)
        raise
    db.refresh(product)
    return product


@router.patch("/{product_id}", response_model=ProductPublic)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    product = db.scalar(
        select(Product)
        .where(
            Product.id == product_id,
            Product.vendor_id == vendor.id,
            Product.is_active.is_(True),
        )
        .with_for_update()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    changes = payload.model_dump(exclude_unset=True)
    next_selling = changes.get("selling_price", product.selling_price)
    next_offer = changes.get("offer_price", product.offer_price)
    if next_offer is not None and Decimal(next_offer) > Decimal(next_selling):
        raise HTTPException(
            status_code=422, detail="offer_price cannot be greater than selling_price"
        )
    for key, value in changes.items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    vendor: Vendor = Depends(current_vendor),
    db: Session = Depends(get_db),
):
    product = db.scalar(
        select(Product)
        .where(
            Product.id == product_id,
            Product.vendor_id == vendor.id,
            Product.is_active.is_(True),
        )
        .with_for_update()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product.is_active = False
    db.commit()


@router.get("/{product_id}", response_model=MarketplaceProduct)
def product_details(product_id: int, db: Session = Depends(get_db)):
    row = db.execute(
        select(Product, Vendor)
        .join(Vendor, Vendor.id == Product.vendor_id)
        .where(
            Product.id == product_id,
            Product.is_active.is_(True),
            Vendor.is_active.is_(True),
        )
    ).first()
    if not row:
        raise HTTPException(404, "Product not found")
    return _marketplace_row(*row)
