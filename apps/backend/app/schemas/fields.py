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


Phone = Annotated[
    str, Field(min_length=8, max_length=32), AfterValidator(normalize_phone)
]
WebURL = Annotated[str, Field(max_length=500), AfterValidator(validate_url)]
