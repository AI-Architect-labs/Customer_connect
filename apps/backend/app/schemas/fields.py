from datetime import datetime, timezone
from typing import Annotated
from urllib.parse import urlsplit

from pydantic import AfterValidator, Field

from ..services.whatsapp import normalize_phone


def validate_url(raw: str) -> str:
    parsed = urlsplit(raw)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or any(ch.isspace() or ord(ch) < 32 or ch == "\\" for ch in raw)
    ):
        raise ValueError("Enter a complete HTTP or HTTPS URL")
    return raw


def as_utc(value: datetime) -> datetime:
    # SQLite returns naive UTC values, which browsers would otherwise read as local time.
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


COMMON_PASSWORDS = {
    "password", "password1", "password123", "passw0rd", "12345678", "123456789",
    "1234567890", "87654321", "11111111", "00000000", "qwerty123", "qwertyuiop",
    "abcd1234", "iloveyou", "admin123", "welcome1", "welcome123", "india123",
}


def strong_enough(value: str) -> str:
    if value.lower() in COMMON_PASSWORDS or len(set(value)) < 4:
        raise ValueError("Choose a password that is harder to guess")
    return value


NewPassword = Annotated[
    str, Field(min_length=8, max_length=128), AfterValidator(strong_enough)
]
Timestamp = Annotated[datetime, AfterValidator(as_utc)]
Phone = Annotated[
    str, Field(min_length=8, max_length=32), AfterValidator(normalize_phone)
]
WebURL = Annotated[str, Field(max_length=500), AfterValidator(validate_url)]
