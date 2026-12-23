"""Give a verified vendor a temporary password from a trusted operator shell."""

import argparse
import secrets

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from apps.backend.app.core.security import hash_password
from apps.backend.app.db.session import SessionLocal
from apps.backend.app.models import AuthSession, User, Vendor


def reset_password(db: Session, vendor_id: int, slug: str) -> str:
    owner = db.scalar(
        select(User)
        .join(Vendor, Vendor.owner_user_id == User.id)
        .where(Vendor.id == vendor_id, Vendor.slug == slug)
        .with_for_update()
    )
    if owner is None:
        raise ValueError("No vendor matches that ID and slug.")
    temporary = secrets.token_urlsafe(12)
    owner.password_hash = hash_password(temporary)
    db.execute(delete(AuthSession).where(AuthSession.user_id == owner.id))
    return temporary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", type=int, required=True, help="Vendor ID")
    parser.add_argument("--slug", required=True, help="Current storefront slug")
    args = parser.parse_args()
    try:
        with SessionLocal.begin() as db:
            temporary = reset_password(db, args.id, args.slug)
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")
    print(f"Temporary password for vendor {args.id}: {temporary}")
    print("Share it privately. The vendor should change it under Business profile after signing in.")


if __name__ == "__main__":
    main()
