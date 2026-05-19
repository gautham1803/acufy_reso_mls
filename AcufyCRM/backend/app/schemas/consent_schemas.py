"""Consent Pydantic v2 schemas."""
from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.consent import ConsentAction, ConsentType


class ConsentGrant(BaseModel):
    contact_id: UUID
    type: ConsentType
    source: str = Field(..., min_length=1)
    ip_address: str | None = None
    user_agent: str | None = None


class ConsentRevoke(BaseModel):
    contact_id: UUID
    type: ConsentType
    source: str = Field(..., min_length=1)
    ip_address: str | None = None
    user_agent: str | None = None


class ConsentRecordOut(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    team_id: UUID
    contact_id: UUID
    type: ConsentType
    action: ConsentAction
    source: str
    ip_address: str | None
    user_agent: str | None
    created_at: datetime
