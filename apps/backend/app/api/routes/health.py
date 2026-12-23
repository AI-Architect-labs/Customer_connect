from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ...models import (
    AuthSession,
    Feedback,
    MediaFile,
    Order,
    OrderEvent,
    Product,
    User,
    Vendor,
)
from ..deps import get_db

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
def ready(db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        for model in (
            User,
            Vendor,
            Product,
            Order,
            OrderEvent,
            Feedback,
            MediaFile,
            AuthSession,
        ):
            db.execute(select(model).limit(0))
    except SQLAlchemyError:
        raise HTTPException(503, "Database unavailable or migrations pending") from None
    return {"status": "ready"}
