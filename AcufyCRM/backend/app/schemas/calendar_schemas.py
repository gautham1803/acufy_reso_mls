"""Calendar Pydantic v2 schemas."""
from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CalendarEventCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: str | None = None
    start: datetime
    end: datetime
    location: str | None = None
    attendee_emails: list[str] = Field(default_factory=list)
    contact_id: UUID | None = None
    deal_id: UUID | None = None


class CalendarEventUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    start: datetime | None = None
    end: datetime | None = None
    location: str | None = None
    attendee_emails: list[str] | None = None


class CalendarEventOut(BaseModel):
    id: str
    title: str
    description: str | None
    start: datetime
    end: datetime
    location: str | None
    attendee_emails: list[str]
    provider_event_id: str
    provider: str


class TimeSlotOut(BaseModel):
    start: datetime
    end: datetime
    available: bool


class CalendarAuthUrl(BaseModel):
    url: str
    state: str


class CalendarIntegrationOut(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    user_id: UUID
    provider: str
    token_expires_at: datetime | None
    scopes: list[str]
    created_at: datetime
