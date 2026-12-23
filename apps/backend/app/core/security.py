import base64
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from sqlalchemy import delete
from sqlalchemy.orm import Session

from ..models.auth_session import AuthSession
from .config import settings

PBKDF2_ITERATIONS = 600_000
JWT_ALGORITHM = "HS256"
COOKIE_NAME = "cc_session"
BROWSER_HEADER = "CustomerConnect"


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return "pbkdf2_sha256${}${}${}".format(
        PBKDF2_ITERATIONS,
        base64.urlsafe_b64encode(salt).decode(),
        base64.urlsafe_b64encode(digest).decode(),
    )


def verify_password(plain_password: str, stored_hash: str) -> bool:
    try:
        algorithm, count, salt, expected = stored_hash.split("$", 3)
        iterations = int(count)
        if algorithm != "pbkdf2_sha256" or not 1 <= iterations <= 2_000_000:
            return False
        actual = hashlib.pbkdf2_hmac(
            "sha256",
            plain_password.encode(),
            base64.urlsafe_b64decode(salt),
            iterations,
        )
        return hmac.compare_digest(actual, base64.urlsafe_b64decode(expected))
    except (ValueError, TypeError):
        return False


def account_key(email: str) -> str:
    """Identify an account in memory without holding its address."""
    return hashlib.sha256(email.strip().lower().encode()).hexdigest()


def token_digest(identifier: str) -> str:
    return hashlib.sha256(identifier.encode()).hexdigest()


def create_access_token(db: Session, user_id: int) -> str:
    now = datetime.now(timezone.utc)
    expires = now + timedelta(minutes=settings.access_token_expire_minutes)
    identifier = secrets.token_urlsafe(32)
    db.execute(
        delete(AuthSession).where(AuthSession.expires_at <= int(now.timestamp()))
    )
    db.add(
        AuthSession(
            token_id=token_digest(identifier),
            user_id=user_id,
            expires_at=int(expires.timestamp()),
        )
    )
    return jwt.encode(
        {"sub": str(user_id), "exp": expires, "iat": now, "jti": identifier},
        settings.jwt_secret,
        algorithm=JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> tuple[int, str]:
    claims = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[JWT_ALGORITHM],
        options={"require": ["sub", "exp", "iat", "jti"]},
    )
    return int(claims["sub"]), token_digest(claims["jti"])
