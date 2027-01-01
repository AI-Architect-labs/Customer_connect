import ipaddress
import re
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import HTTPException
from PIL import Image, UnidentifiedImageError
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..core.config import settings
from ..models import MediaFile

MAX_BYTES = 5 * 1024 * 1024
MAX_PIXELS = 16_000_000
MAX_DATABASE_IMAGES = 200  # Per vendor, to protect a small database.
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
    db: Session, data: bytes, content_type: str | None, vendor_id: int
) -> tuple[Path | None, str]:
    """Store a processed image. Returns the file to remove if the caller's commit fails, and its URL."""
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
    url = f"/media/{relative.as_posix()}"
    if settings.media_storage == "database":
        stored = select(func.count()).select_from(MediaFile).where(MediaFile.vendor_id == vendor_id)
        if db.scalar(stored) >= MAX_DATABASE_IMAGES:
            raise HTTPException(409, "This store has reached its photo limit")
        db.add(MediaFile(vendor_id=vendor_id, path=url, content=encoded.getvalue()))
        return None, url
    destination = Path(settings.media_root) / relative
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(encoded.getvalue())
    except OSError:
        destination.unlink(missing_ok=True)
        raise HTTPException(503, "Image storage unavailable") from None
    return destination, url


def commit_image(db: Session, destination: Path | None) -> None:
    """Commit a saved image, removing its file if the record cannot be stored."""
    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        if destination:
            destination.unlink(missing_ok=True)
        raise
