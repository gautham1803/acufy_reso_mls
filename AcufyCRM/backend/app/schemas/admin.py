"""Pydantic schemas for admin endpoints (teams, users, pipeline, custom fields)."""
from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, model_validator

from app.models.custom_field import CustomFieldEntityType, CustomFieldType
from app.models.user import UserRole


# ── Team ─────────────────────────────────────────────────────────────────────
class TeamCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    timezone: str = "UTC"
    default_currency: str = Field("USD", min_length=3, max_length=3)
    company_signature_block: str | None = None
    active_rule_packs: list[str] = ["universal"]


class TeamUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    timezone: str | None = None
    default_currency: str | None = Field(None, min_length=3, max_length=3)
    company_signature_block: str | None = None
    active_rule_packs: list[str] | None = None


class TeamOut(BaseModel):
    id: UUID
    name: str
    timezone: str
    default_currency: str
    company_signature_block: str | None
    active_rule_packs: list[str]
    pipeline_stages: list[dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── User invite ───────────────────────────────────────────────────────────────
class UserInvite(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)
    role: UserRole = UserRole.rep


class UserOut(BaseModel):
    id: UUID
    team_id: UUID
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserRoleUpdate(BaseModel):
    role: UserRole


# ── Pipeline stages ───────────────────────────────────────────────────────────
class PipelineStageCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    position: int = Field(..., ge=1)
    probability: int = Field(..., ge=0, le=100)
    is_won: bool = False
    is_lost: bool = False
    color: str = Field("#94a3b8", pattern=r"^#[0-9a-fA-F]{6}$")

    @model_validator(mode="after")
    def validate_won_lost_exclusive(self) -> "PipelineStageCreate":
        if self.is_won and self.is_lost:
            raise ValueError("A stage cannot be both won and lost")
        return self


class PipelineStageOut(BaseModel):
    id: UUID
    team_id: UUID
    name: str
    position: int
    probability: int
    is_won: bool
    is_lost: bool
    color: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Team members ──────────────────────────────────────────────────────────────
class AddTeamMember(BaseModel):
    user_id: UUID
    role: UserRole = UserRole.rep


# ── Custom fields ─────────────────────────────────────────────────────────────
class CustomFieldCreate(BaseModel):
    entity_type: CustomFieldEntityType
    name: str = Field(..., min_length=1, max_length=100)
    field_type: CustomFieldType
    options: dict[str, Any] | None = None
    is_required: bool = False


class CustomFieldOut(BaseModel):
    id: UUID
    team_id: UUID
    entity_type: CustomFieldEntityType
    name: str
    field_type: CustomFieldType
    options: dict[str, Any] | None
    is_required: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
