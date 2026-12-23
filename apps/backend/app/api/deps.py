import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.security import BROWSER_HEADER, COOKIE_NAME, decode_access_token
from ..db.session import SessionLocal
from ..models.auth_session import AuthSession
from ..models.user import User
from ..models.vendor import Vendor

bearer = HTTPBearer(auto_error=False)


def get_db():
    with SessionLocal() as db:
        yield db


def check_browser_write(request: Request) -> None:
    origin = request.headers.get("origin")
    if request.headers.get("x-requested-with") != BROWSER_HEADER or (
        origin and origin not in settings.cors_origin_list
    ):
        raise HTTPException(403, "Untrusted browser request")


def current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    token = credentials.credentials if credentials else request.cookies.get(COOKIE_NAME)
    if not token:
        raise HTTPException(401, "Authentication required")
    if not credentials and request.method not in {"GET", "HEAD", "OPTIONS"}:
        check_browser_write(request)
    try:
        user_id, digest = decode_access_token(token)
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(401, "Invalid or expired session") from None
    user = db.scalar(
        select(User)
        .join(AuthSession, AuthSession.user_id == User.id)
        .where(
            AuthSession.token_id == digest, User.id == user_id, User.is_active.is_(True)
        )
    )
    if not user:
        raise HTTPException(401, "Invalid or expired session")
    request.state.session_digest = digest
    return user


def current_vendor(
    user: User = Depends(current_user), db: Session = Depends(get_db)
) -> Vendor:
    vendor = db.scalar(
        select(Vendor).where(
            Vendor.owner_user_id == user.id, Vendor.is_active.is_(True)
        )
    )
    if user.role != "vendor" or not vendor:
        raise HTTPException(403, "Active vendor profile required")
    return vendor
