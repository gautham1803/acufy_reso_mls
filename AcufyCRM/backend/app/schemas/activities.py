"""Activity Pydantic v2 schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.activity import ActivityType


class ActivityCreate(BaseModel):
    type: ActivityType
    subject: str = Field(..., min_length=1)
    body: str | None = None
    occurred_at: datetime
    contact_id: UUID | None = None
    account_id: UUID | None = None
    deal_id: UUID | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ActivityUpdate(BaseModel):
    subject: str | None = None
    body: str | None = None
    occurred_at: datetime | None = None
    metadata: dict[str, Any] | None = None


class ActivityOut(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    team_id: UUID
    type: ActivityType
    subject: str
    body: str | None
    occurred_at: datetime
    contact_id: UUID | None
    account_id: UUID | None
    deal_id: UUID | None
    user_id: UUID
    metadata_: dict[str, Any] = Field(alias="metadata_")
    created_at: datetime
    updated_at: datetime
