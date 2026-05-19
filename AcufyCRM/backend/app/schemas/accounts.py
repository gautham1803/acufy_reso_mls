"""Account Pydantic v2 schemas."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class AddressSchema(BaseModel):
    street: str | None = None
    city: str | None = None
    state: str | None = None
    postal_code: str | None = None
    country: str | None = None


class AccountCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    domain: str | None = Field(None, max_length=255)
    industry: str | None = Field(None, max_length=100)
    size: int | None = Field(None, ge=1)
    annual_revenue: Decimal | None = Field(None, ge=0)
    description: str | None = None
    website: str | None = Field(None, max_length=512)
    phone: str | None = Field(None, max_length=50)
    address_json: AddressSchema | None = None
    custom_fields: dict[str, Any] = Field(default_factory=dict)
    owner_user_id: UUID | None = None


class AccountUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    domain: str | None = None
    industry: str | None = None
    size: int | None = None
    annual_revenue: Decimal | None = None
    description: str | None = None
    website: str | None = None
    phone: str | None = None
    address_json: AddressSchema | None = None
    custom_fields: dict[str, Any] | None = None
    owner_user_id: UUID | None = None


class AccountOut(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    team_id: UUID
    name: str
    domain: str | None
    industry: str | None
    size: int | None
    annual_revenue: Decimal | None
    description: str | None
    website: str | None
    phone: str | None
    address_json: dict[str, Any] | None
    custom_fields: dict[str, Any]
    owner_user_id: UUID | None
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None


class AccountMergeRequest(BaseModel):
    winner_id: UUID = Field(..., description="The account ID to keep as canonical")
