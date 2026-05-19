"""Contact Pydantic v2 schemas."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from app.models.contact import ContactStage, PreApprovalStatus


class ContactCreate(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=150)
    last_name: str = Field(..., min_length=1, max_length=150)
    email: EmailStr | None = None
    phone: str | None = Field(None, max_length=50)
    account_id: UUID | None = None
    stage: ContactStage = ContactStage.lead
    consent_sms: bool = False
    consent_email: bool = False
    consent_source: str | None = None
    lead_score: int = Field(0, ge=0, le=100)
    custom_fields: dict[str, Any] = Field(default_factory=dict)
    owner_user_id: UUID | None = None
    # Real-estate lead fields
    budget_min: Decimal | None = None
    budget_max: Decimal | None = None
    timeline_months: int | None = None
    lead_source: str | None = None
    property_type_preference: str | None = None
    property_label: str | None = None
    # Pre-approval & referral
    pre_approval_status: PreApprovalStatus | None = None
    pre_approval_amount: Decimal | None = None
    pre_approval_expiry: date | None = None
    referral_source: str | None = None


class ContactUpdate(BaseModel):
    first_name: str | None = Field(None, min_length=1, max_length=150)
    last_name: str | None = Field(None, min_length=1, max_length=150)
    email: EmailStr | None = None
    phone: str | None = None
    account_id: UUID | None = None
    stage: ContactStage | None = None
    consent_sms: bool | None = None
    consent_email: bool | None = None
    consent_source: str | None = None
    lead_score: int | None = Field(None, ge=0, le=100)
    custom_fields: dict[str, Any] | None = None
    owner_user_id: UUID | None = None
    # Real-estate lead fields
    budget_min: Decimal | None = None
    budget_max: Decimal | None = None
    timeline_months: int | None = None
    lead_source: str | None = None
    property_type_preference: str | None = None
    property_label: str | None = None
    # Pre-approval & referral
    pre_approval_status: PreApprovalStatus | None = None
    pre_approval_amount: Decimal | None = None
    pre_approval_expiry: date | None = None
    referral_source: str | None = None


class ContactOut(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    team_id: UUID
    first_name: str
    last_name: str
    email: str | None
    phone: str | None
    account_id: UUID | None
    stage: ContactStage
    consent_sms: bool
    consent_email: bool
    consent_source: str | None
    consent_timestamp: datetime | None
    unsubscribed_at: datetime | None
    lead_score: int
    custom_fields: dict[str, Any]
    owner_user_id: UUID | None
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
    # Real-estate lead fields
    budget_min: Decimal | None = None
    budget_max: Decimal | None = None
    timeline_months: int | None = None
    lead_source: str | None = None
    property_type_preference: str | None = None
    property_label: str | None = None
    acufy_homes_user_id: int | None = None
    last_activity_at: datetime | None = None
    # Pre-approval & referral
    pre_approval_status: PreApprovalStatus | None = None
    pre_approval_amount: Decimal | None = None
    pre_approval_expiry: date | None = None
    referral_source: str | None = None


class ContactConvertRequest(BaseModel):
    stage: ContactStage = ContactStage.prospect
    account_id: UUID | None = None
