from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models.vendor import Vendor


def get_by_owner(db: Session, owner_user_id: int) -> Vendor | None:
    return db.scalar(select(Vendor).where(Vendor.owner_user_id == owner_user_id, Vendor.is_active.is_(True)))


def get_by_slug(db: Session, slug: str) -> Vendor | None:
    return db.scalar(select(Vendor).where(Vendor.slug == slug, Vendor.is_active.is_(True)))


def slug_exists(db: Session, slug: str) -> bool:
    return db.scalar(select(Vendor.id).where(Vendor.slug == slug)) is not None
