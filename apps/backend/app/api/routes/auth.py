from time import monotonic

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ...core.config import settings
from ...core.security import (
    BROWSER_HEADER,
    COOKIE_NAME,
    account_key,
    create_access_token,
    hash_password,
    verify_password,
)
from ...core.traffic import SlidingWindow
from ...models.auth_session import AuthSession
from ...models.user import User
from ...models.vendor import Vendor
from ...repositories.vendors import slug_exists
from ...schemas.auth import (
    LoginRequest,
    PasswordChange,
    TokenResponse,
    VendorRegistration,
)
from ...services.slug import unique_slug
from ..deps import check_browser_write, current_user, get_db

router = APIRouter()
_DUMMY_PASSWORD_HASH = hash_password("disabled-account")
# Slows guessing spread over many addresses. Per-address limits are in core/traffic.py.
_failures = SlidingWindow(10, 900)


def issue_session(
    request: Request, response: Response, db: Session, user: User, vendor: Vendor
):
    browser = request.headers.get("x-requested-with") == BROWSER_HEADER
    if browser:
        check_browser_write(request)
    token = create_access_token(db, user.id)
    db.commit()
    response.headers["Cache-Control"] = "no-store"
    if browser:
        response.set_cookie(
            COOKIE_NAME,
            token,
            max_age=settings.access_token_expire_minutes * 60,
            path=settings.api_prefix,
            httponly=True,
            secure=settings.environment == "production",
            samesite="lax",
        )
    return TokenResponse(
        access_token=None if browser else token,
        vendor_id=vendor.id,
        vendor_slug=vendor.slug,
    )


@router.post(
    "/register/vendor",
    response_model=TokenResponse,
    response_model_exclude_none=True,
    status_code=status.HTTP_201_CREATED,
)
def register_vendor(
    payload: VendorRegistration,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    if db.scalar(select(User.id).where(User.email == payload.email.lower())):
        raise HTTPException(409, "Email is already registered")
    user = User(
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        role="vendor",
    )
    try:
        db.add(user)
        db.flush()
        slug = unique_slug(
            payload.requested_slug or payload.business_name,
            lambda candidate: (
                candidate in {"me", "brand-board"} or slug_exists(db, candidate)
            ),
        )
        vendor = Vendor(
            owner_user_id=user.id,
            slug=slug,
            **payload.model_dump(exclude={"email", "password", "requested_slug"}),
        )
        db.add(vendor)
        db.flush()
        return issue_session(request, response, db, user, vendor)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409, "Registration conflicted with another request. Please retry."
        ) from None


@router.post("/login", response_model=TokenResponse, response_model_exclude_none=True)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    key = account_key(payload.email)
    if _failures.exhausted(key, monotonic()):
        raise HTTPException(
            429,
            "Too many failed sign-ins for this account. Try again in 15 minutes.",
            headers={"Retry-After": str(_failures.seconds)},
        )
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    valid = verify_password(
        payload.password, user.password_hash if user else _DUMMY_PASSWORD_HASH
    )
    if not user or not valid or not user.is_active or user.role != "vendor":
        _failures.allow(key, monotonic())
        raise HTTPException(401, "Invalid email or password")
    _failures.forget(key)
    vendor = db.scalar(
        select(Vendor).where(
            Vendor.owner_user_id == user.id, Vendor.is_active.is_(True)
        )
    )
    if not vendor:
        raise HTTPException(403, "Vendor profile is not active")
    return issue_session(request, response, db, user, vendor)


@router.post("/logout", status_code=204)
def logout(
    request: Request,
    response: Response,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    db.execute(
        delete(AuthSession).where(AuthSession.token_id == request.state.session_digest)
    )
    db.commit()
    response.delete_cookie(
        COOKIE_NAME,
        path=settings.api_prefix,
        httponly=True,
        secure=settings.environment == "production",
        samesite="lax",
    )
    response.headers["Cache-Control"] = "no-store"


@router.post("/password", status_code=204)
def change_password(
    payload: PasswordChange,
    request: Request,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(403, "Current password is incorrect")
    user.password_hash = hash_password(payload.new_password)
    # Keep this browser signed in and sign out every other one.
    db.execute(
        delete(AuthSession).where(
            AuthSession.user_id == user.id,
            AuthSession.token_id != request.state.session_digest,
        )
    )
    db.commit()
