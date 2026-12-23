from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .fields import Timestamp

Topic = Literal[
    "finding", "ordering", "whatsapp", "tracking", "account", "catalogue", "service", "other"
]


class FeedbackCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    rating: int = Field(ge=1, le=5)
    ease: int | None = Field(None, ge=1, le=5)
    topic: Topic | None = None
    problem: str | None = Field(None, max_length=1000)
    suggestion: str | None = Field(None, max_length=1000)
    comment: str | None = Field(None, max_length=1000)
    # Hidden from people. Automated form fillers complete it and are discarded.
    website: str | None = Field(None, max_length=200)

    @field_validator("problem", "suggestion", "comment")
    @classmethod
    def blank_is_missing(cls, value):
        return value or None


class OrderFeedbackCreate(FeedbackCreate):
    share_with_vendor: bool = False


class VendorFeedbackCreate(FeedbackCreate):
    order_id: int | None = None


class FeedbackReceipt(BaseModel):
    received: bool = True


class SharedFeedback(BaseModel):
    """What a store sees. Omits the operator's review state."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    order_id: int
    rating: int
    ease: int | None
    problem: str | None
    suggestion: str | None
    comment: str | None
    created_at: Timestamp
