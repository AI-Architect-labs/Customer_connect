import ipaddress
import re
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import HTTPException
from PIL import Image, UnidentifiedImageError

from ..core.config import settings

MAX_BYTES = 5 * 1024 * 1024
MAX_PIXELS = 16_000_000
FORMATS = {"image/jpeg": "JPEG", "image/png": "PNG", "image/webp": "WEBP"}
MANAGED = re.compile(r"/media/products/[0-9]+/[0-9a-f]{32}\.(?:jpg|png|webp)\Z")


def public_image_url(value: str | None) -> str | None:
    if not value:
        return None
    try:
        parts = urlsplit(value)
        host = parts.hostname
    except ValueError:
        return None
    if MANAGED.fullmatch(parts.path):
        return settings.public_api_origin.rstrip("/") + parts.path
    if (
        parts.scheme in {"http", "https"}
        and host
        and not parts.username
        and not parts.password
    ):
        return value
    return None


def handoff_image_url(value: str | None) -> str | None:
    value = public_image_url(value)
    if not value:
        return None
    host = (urlsplit(value).hostname or "").lower().rstrip(".")
    if "." not in host or host.endswith((".localhost", ".local", ".internal")):
        return None
    try:
        if not ipaddress.ip_address(host).is_global:
            return None
    except ValueError:
        pass
    return value


def save_image(
    data: bytes, content_type: str | None, vendor_id: int
) -> tuple[Path, str]:
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Image must be 5 MB or smaller")
    expected = FORMATS.get(content_type or "")
    if not expected:
        raise HTTPException(415, "Choose a JPEG, PNG or WebP image")
    try:
        with Image.open(BytesIO(data), formats=[expected]) as source:
            if source.width * source.height > MAX_PIXELS:
                raise HTTPException(413, "Image exceeds 16 megapixels")
            source.load()
            from PIL import ImageOps

            pixels = ImageOps.exif_transpose(source).convert(
                "RGBA"
                if "A" in source.getbands() or "transparency" in source.info
                else "RGB"
            )
            pixels.thumbnail((1920, 1920))
            encoded = BytesIO()
            pixels.save(encoded, format="WEBP", quality=85)
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise HTTPException(415, "Image data could not be decoded") from None
    relative = Path("products") / str(vendor_id) / f"{uuid4().hex}.webp"
    destination = Path(settings.media_root) / relative
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(encoded.getvalue())
    except OSError:
        destination.unlink(missing_ok=True)
        raise HTTPException(503, "Image storage unavailable") from None
    return destination, f"/media/{relative.as_posix()}"
