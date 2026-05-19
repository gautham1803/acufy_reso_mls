"""Property Pydantic v2 schemas."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.property import PropertyStatus


class PropertyCreate(BaseModel):
    listing_key: str | None = Field(None, max_length=100)
    street_address: str | None = Field(None, max_length=255)
    city: str | None = Field(None, max_length=100)
    state: str | None = Field(None, max_length=50)
    zip_code: str | None = Field(None, max_length=20)
    list_price: Decimal | None = None
    property_status: PropertyStatus = PropertyStatus.active
    assigned_agent_id: UUID | None = None
    mls_data: dict[str, Any] = Field(default_factory=dict)


class PropertyUpdate(BaseModel):
    listing_key: str | None = Field(None, max_length=100)
    street_address: str | None = Field(None, max_length=255)
    city: str | None = Field(None, max_length=100)
    state: str | None = Field(None, max_length=50)
    zip_code: str | None = Field(None, max_length=20)
    list_price: Decimal | None = None
    property_status: PropertyStatus | None = None
    assigned_agent_id: UUID | None = None
    mls_data: dict[str, Any] | None = None


class PropertyOut(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    team_id: UUID
    listing_key: str | None
    street_address: str | None
    city: str | None
    state: str | None
    zip_code: str | None
    list_price: Decimal | None
    property_status: PropertyStatus
    assigned_agent_id: UUID | None
    mls_data: dict[str, Any]
    created_at: datetime
    updated_at: datetime
