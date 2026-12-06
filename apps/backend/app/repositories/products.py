from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..models.product import Product
from ..models.vendor import Vendor


def marketplace_search(
    db: Session,
    query: str | None = None,
    city: str | None = None,
    business_type: str | None = None,
    limit: int = 50,
):
    stmt = (
        select(Product, Vendor)
        .join(Vendor, Vendor.id == Product.vendor_id)
        .where(Product.is_active.is_(True), Vendor.is_active.is_(True))
    )
    if query:
        needle = f"%{query.strip()}%"
        stmt = stmt.where(or_(Product.name.ilike(needle), Product.category.ilike(needle), Product.description.ilike(needle)))
    if city:
        stmt = stmt.where(Vendor.city.ilike(f"%{city.strip()}%"))
    if business_type:
        stmt = stmt.where(Vendor.business_type.ilike(f"%{business_type.strip()}%"))
    stmt = stmt.order_by(Product.created_at.desc()).limit(limit)
    return db.execute(stmt).all()
