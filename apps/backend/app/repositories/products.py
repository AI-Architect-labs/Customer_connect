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
):
    stmt = (
        select(Product, Vendor)
        .join(Vendor, Vendor.id == Product.vendor_id)
        .where(Product.is_active.is_(True), Vendor.is_active.is_(True))
    )
    if query:
        needle = f"%{query.strip()}%"
        stmt = stmt.where(
            or_(
                Vendor.business_name.ilike(needle),
                Product.name.ilike(needle),
                Product.category.ilike(needle),
                Product.description.ilike(needle),
            )
        )
    if city:
        stmt = stmt.where(Vendor.city.ilike(f"%{city.strip()}%"))
    if business_type:
        stmt = stmt.where(Vendor.business_type.ilike(f"%{business_type.strip()}%"))
    if stock_status:
        stmt = stmt.where(Product.stock_status == stock_status)
    price = func.coalesce(Product.offer_price, Product.selling_price)
    if sort != "newest":
        stmt = stmt.order_by(price.asc() if sort == "price_asc" else price.desc())
    stmt = stmt.order_by(Product.id.desc()).offset(offset).limit(limit)
    return db.execute(stmt).all()
