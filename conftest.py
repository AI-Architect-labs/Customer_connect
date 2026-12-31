"""Isolate every test run from the developer's private .env, database and uploads."""

import os
import tempfile
from pathlib import Path
from secrets import token_hex

_scratch = Path(tempfile.mkdtemp(prefix="customer-connect-tests-"))
# Process variables take precedence over .env in pydantic-settings.
os.environ.update(
    ENVIRONMENT="test",
    DATABASE_URL=f"sqlite:///{(_scratch / 'unused.db').as_posix()}",
    JWT_SECRET=token_hex(32),
    CORS_ORIGINS="http://localhost:3000",
    PUBLIC_API_ORIGIN="http://localhost:8000",
    DEFAULT_PHONE_REGION="IN",
    SHOP_DOMAIN="",
    MEDIA_ROOT=str(_scratch / "uploads"),
)
