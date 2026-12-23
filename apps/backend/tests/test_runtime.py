from secrets import token_hex

import pytest
from pydantic import ValidationError

from apps.backend.app.core.config import Settings
from apps.backend.app.core.traffic import SlidingWindow
from apps.backend.app.services.media import handoff_image_url


def test_production_configuration_fails_closed():
    valid = dict(
        environment="production",
        cors_origins="https://shop.example.org",
        public_api_origin="https://shop.example.org",
        jwt_secret=token_hex(32),
        database_url="postgresql+psycopg://db/customer_connect",
    )
    assert Settings(_env_file=None, **valid).environment == "production"
    for field, value in [
        ("jwt_secret", "development-only-change-locally-before-use"),
        ("database_url", "sqlite:///local.db"),
        ("cors_origins", "*"),
        ("public_api_origin", "http://shop.example.org"),
    ]:
        with pytest.raises(ValidationError):
            Settings(_env_file=None, **{**valid, field: value})


def test_write_quota_expires_and_is_separate_per_client():
    quota = SlidingWindow(2, 60, capacity=2)
    assert quota.allow("first", 0) and quota.allow("first", 1)
    assert not quota.allow("first", 2)
    assert quota.allow("second", 2)
    assert not quota.allow("third", 3)
    assert quota.allow("first", 60)
    assert quota.allow("third", 65)


def test_handoff_omits_development_and_private_hosts():
    for host in ["localhost", "127.0.0.1", "192.168.1.1", "catalogue.local"]:
        assert handoff_image_url(f"http://{host}/sample.jpg") is None
    assert (
        handoff_image_url("https://images.example.org/sample.jpg")
        == "https://images.example.org/sample.jpg"
    )


def test_private_env_files_cannot_change_the_token_algorithm(tmp_path):
    env = tmp_path / ".env"
    env.write_text("JWT_ALGORITHM=none\n", encoding="utf-8")
    assert not hasattr(Settings(_env_file=env), "jwt_algorithm")
