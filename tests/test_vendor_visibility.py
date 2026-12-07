import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from apps.backend.app.db.base import Base
from apps.backend.app.models import User, Vendor
from scripts.vendor_visibility import set_visibility


def test_visibility_requires_matching_identity_and_preserves_records():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        user = User(email="operator-test@example.com", password_hash="fixture")
        db.add(user)
        db.flush()
        vendor = Vendor(
            owner_user_id=user.id,
            business_name="Test studio",
            business_type="Art",
            slug="test-studio",
            whatsapp_number="15550100000",
        )
        db.add(vendor)
        db.commit()
        with pytest.raises(ValueError, match="No vendor"):
            set_visibility(db, vendor.id, "another-studio", False)
        assert vendor.is_active
        for active in (False, False, True):
            set_visibility(db, vendor.id, vendor.slug, active)
            db.commit()
            assert db.get(Vendor, vendor.id).is_active is active
