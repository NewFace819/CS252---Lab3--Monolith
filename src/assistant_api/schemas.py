"""HTTP request/response schemas — the public API contract (v1)."""

from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, Field, field_validator

from assistant_core.models import Intent, Source


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000, examples=["tuition for 18 credits and 2 retake"])
    session_id: str = Field(default="anonymous", max_length=64)

    @field_validator("message")
    @classmethod
    def _not_blank(cls, value: str) -> str:
        """Lab 8 (red-team X07): min_length=1 let "   " through; a message of only whitespace is empty too."""
        if not value.strip():
            raise ValueError("message must not be blank")
        return value


class ChatResponse(BaseModel):
    answer: str
    intent: Intent
    sources: list[Source] = []
    degraded: bool = False
    escalate: bool = False
    path: str = "deterministic"
    confidence: float | None = None
    request_id: str


class FeedbackIn(BaseModel):
    request_id: str = Field(min_length=1, max_length=64)
    rating: int = Field(ge=-1, le=1, description="-1 = thumbs down, 0 = neutral, 1 = thumbs up")
    comment: str | None = Field(default=None, max_length=500)


class FeedbackOut(FeedbackIn):
    id: int
    created_at: datetime

    @field_validator("created_at")
    @classmethod
    def _as_utc(cls, value: datetime) -> datetime:
        # SQLite drops the timezone when it stores a datetime; every value we save is UTC.
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


class Weather(BaseModel):
    temperature_c: float
    wind_kmh: float
    description: str
    observed_at: str
    stale: bool = False  # True when served from cache after an upstream failure


class ErrorBody(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorBody
