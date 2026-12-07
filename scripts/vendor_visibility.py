"""Change a single storefront's visibility from a trusted operator shell."""

import argparse

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from apps.backend.app.db.session import SessionLocal
from apps.backend.app.models import AuthSession, Vendor


def set_visibility(db: Session, vendor_id: int, slug: str, active: bool) -> None:
    vendor = db.scalar(
        select(Vendor)
        .where(Vendor.id == vendor_id, Vendor.slug == slug)
        .with_for_update()
    )
    if vendor is None:
        raise ValueError("No vendor matches that ID and slug.")
    vendor.is_active = active
    if not active:
        db.execute(delete(AuthSession).where(AuthSession.user_id == vendor.owner_user_id))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["suspend", "restore"])
    parser.add_argument("--id", type=int, required=True, help="Vendor ID")
    parser.add_argument("--slug", required=True, help="Current storefront slug")
    args = parser.parse_args()
    try:
        with SessionLocal.begin() as db:
            set_visibility(db, args.id, args.slug, args.action == "restore")
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")
    print(
        f"Vendor {args.id} is {'active' if args.action == 'restore' else 'suspended'}."
    )


if __name__ == "__main__":
    main()
