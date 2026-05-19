"""Deal and related Pydantic v2 schemas."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.deal import DealContactRole

_DECIMAL_CONFIG = ConfigDict(from_attributes=True, json_encoders={Decimal: float})


class DealStageOut(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    name: str
    position: int
    probability: int
    is_won: bool
    is_lost: bool
    color: str


class LineItemCreate(BaseModel):
    product_id: UUID
    quantity: Decimal = Field(..., gt=0)
    unit_price: Decimal = Field(..., ge=0)
    discount_pct: Decimal = Field(Decimal("0"), ge=0, le=100)


class LineItemUpdate(BaseModel):
    quantity: Decimal | None = Field(None, gt=0)
    unit_price: Decimal | None = Field(None, ge=0)
    discount_pct: Decimal | None = Field(None, ge=0, le=100)


class LineItemOut(BaseModel):
    model_config = _DECIMAL_CONFIG
    id: UUID
    product_id: UUID
    quantity: Decimal
    unit_price: Decimal
    discount_pct: Decimal
    total: Decimal
    created_at: datetime


class ChecklistItemOut(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    deal_id: UUID
    stage_name: str
    task_name: str
    task_order: int
    is_required: bool
    completed_at: datetime | None
    completed_by_id: UUID | None
    notes: str | None
    created_at: datetime


class ChecklistItemPatch(BaseModel):
    completed: bool
    notes: str | None = None


class DealCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    amount: Decimal | None = Field(None, ge=0)
    currency: str = Field("USD", min_length=3, max_length=3)
    expected_close_date: date | None = None
    probability: int | None = Field(None, ge=0, le=100)
    stage_id: UUID
    contact_id: UUID | None = None
    account_id: UUID | None = None
    description: str | None = None
    custom_fields: dict[str, Any] = Field(default_factory=dict)
    owner_user_id: UUID | None = None
    # Real-estate deal fields
    property_label: str | None = None
    sale_price: Decimal | None = Field(None, ge=0)
    closing_date: date | None = None
    commission_rate: Decimal | None = Field(None, ge=0, le=1)


class DealUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    amount: Decimal | None = None
    currency: str | None = None
    expected_close_date: date | None = None
    probability: int | None = Field(None, ge=0, le=100)
    stage_id: UUID | None = None
    contact_id: UUID | None = None
    account_id: UUID | None = None
    description: str | None = None
    custom_fields: dict[str, Any] | None = None
    owner_user_id: UUID | None = None
    # Real-estate deal fields
    property_label: str | None = None
    sale_price: Decimal | None = None
    closing_date: date | None = None
    commission_rate: Decimal | None = None


class DealStageTransition(BaseModel):
    stage_id: UUID


class DealContactAdd(BaseModel):
    contact_id: UUID
    role: DealContactRole


class DealContactRoleUpdate(BaseModel):
    role: DealContactRole


class DealContactRoleOut(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    deal_id: UUID
    contact_id: UUID
    role: DealContactRole


class DealLostRequest(BaseModel):
    reason: str | None = None
    lost_to_competitor: str | None = None


class DealOut(BaseModel):
    model_config = _DECIMAL_CONFIG
    id: UUID
    team_id: UUID
    name: str
    amount: Decimal | None
    currency: str
    expected_close_date: date | None
    probability: int | None
    stage_id: UUID
    contact_id: UUID | None
    account_id: UUID | None
    owner_user_id: UUID
    description: str | None
    custom_fields: dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
    # Real-estate
    property_label: str | None = None
    sale_price: Decimal | None = None
    closing_date: date | None = None
    commission_rate: Decimal = Decimal("0.0250")
    commission_amount: Decimal | None = None

    @field_validator("custom_fields", mode="before")
    @classmethod
    def coerce_custom_fields(cls, v: Any) -> dict:
        """Coerce JSON-null / None to empty dict so the API never 500s."""
        if v is None:
            return {}
        return v
