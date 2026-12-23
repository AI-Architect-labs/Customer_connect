from decimal import Decimal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..models.product import Product
from ..models.vendor import Vendor


def marketplace_search(
    db: Session,
    query: str | None = None,
    city: str | None = None,
    business_type: str | None = None,
    limit: int = 50,
    offset: int = 0,
    sort: str = "newest",
    stock_status: str | None = None,
    kind: str | None = None,
    category: str | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
):
    stmt = (
        select(Product, Vendor)
        .join(Vendor, Vendor.id == Product.vendor_id)
        .where(Product.is_active.is_(True), Vendor.is_active.is_(True))
    )
    if query:
        needle = query.strip()
        stmt = stmt.where(
            or_(
                Vendor.business_name.icontains(needle, autoescape=True),
                Vendor.business_type.icontains(needle, autoescape=True),
                Product.name.icontains(needle, autoescape=True),
                Product.category.icontains(needle, autoescape=True),
                Product.description.icontains(needle, autoescape=True),
            )
        )
    if city:
        stmt = stmt.where(Vendor.city.icontains(city.strip(), autoescape=True))
    if business_type:
        stmt = stmt.where(
            Vendor.business_type.icontains(business_type.strip(), autoescape=True)
        )
    if stock_status:
        stmt = stmt.where(Product.stock_status == stock_status)
    if kind:
        stmt = stmt.where(Product.kind == kind)
    if category:
        stmt = stmt.where(func.lower(Product.category) == category.strip().lower())
    price = func.coalesce(Product.offer_price, Product.selling_price)
    if min_price is not None:
        stmt = stmt.where(price >= min_price)
    if max_price is not None:
        stmt = stmt.where(price <= max_price)
    if sort != "newest":
        stmt = stmt.order_by(price.asc() if sort == "price_asc" else price.desc())
    stmt = stmt.order_by(Product.id.desc()).offset(offset).limit(limit)
    return db.execute(stmt).all()


def popular_categories(db: Session, limit: int = 12):
    """Categories that currently lead to at least one public listing."""
    key = func.lower(Product.category)
    stmt = (
        select(func.min(Product.category), func.count())
        .join(Vendor, Vendor.id == Product.vendor_id)
        .where(
            Product.is_active.is_(True),
            Vendor.is_active.is_(True),
            Product.category.is_not(None),
            Product.category != "",
        )
        .group_by(key)
        .order_by(func.count().desc(), key)
        .limit(limit)
    )
    return db.execute(stmt).all()
