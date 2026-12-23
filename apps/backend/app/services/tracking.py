"""Unguessable order links. The database stores only a digest of each token."""

import base64
import hashlib
import re
import secrets
from uuid import UUID

TOKEN = re.compile(r"[A-Za-z0-9_-]{43}\Z")


def new_token(request_id: UUID | None = None) -> str:
    """Derive the token from the customer's secret retry key so a retried checkout
    returns the same link, or create a random one when no key was supplied."""
    if request_id is None:
        return secrets.token_urlsafe(32)
    raw = hashlib.sha256(b"customer-connect/tracking/v1\0" + request_id.bytes).digest()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
