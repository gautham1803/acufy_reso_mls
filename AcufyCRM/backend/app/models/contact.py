"""Contact model."""
from __future__ import annotations

import enum
from datetime import datetime
from uuid import UUID

from decimal import Decimal

from datetime import date

from sqlalchemy import Boolean, Date, DateTime, Enum as SAEnum, ForeignKey, Integer, Numeric, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import TenantMixin


class ContactStage(str, enum.Enum):
    lead = "lead"
    prospect = "prospect"
    customer = "customer"
    churned = "churned"


class PreApprovalStatus(str, enum.Enum):
    not_started = "not_started"
    in_progress = "in_progress"
    approved = "approved"
    denied = "denied"


class Contact(Base, TenantMixin):
    __tablename__ = "contacts"

    account_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    first_name: Mapped[str] = mapped_column(String(150), nullable=False)
    last_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    title: Mapped[str | None] = mapped_column(String(200), nullable=True)
    department: Mapped[str | None] = mapped_column(String(200), nullable=True)
    linkedin_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    # Consent
    consent_sms: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    consent_email: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    consent_source: Mapped[str | None] = mapped_column(Text, nullable=True)
    consent_timestamp: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    unsubscribed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # Scoring & stage
    lead_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    stage: Mapped[ContactStage] = mapped_column(
        SAEnum(ContactStage, name="contact_stage", create_type=False),
        nullable=False,
        default=ContactStage.lead,
    )
    custom_fields: Mapped[dict] = mapped_column(  # type: ignore[type-arg]
        JSONB, server_default=text("'{}'::jsonb"), nullable=False
    )
    owner_user_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    # ── Real estate lead extensions ───────────────────────────────────────────
    budget_min: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    budget_max: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    timeline_months: Mapped[int | None] = mapped_column(Integer, nullable=True)
    lead_source: Mapped[str | None] = mapped_column(String(50), nullable=True)
    source_property_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)
    property_type_preference: Mapped[str | None] = mapped_column(String(100), nullable=True)
    acufy_homes_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    viewed_properties: Mapped[list] = mapped_column(  # type: ignore[type-arg]
        JSONB, server_default=text("'[]'::jsonb"), nullable=False
    )
    property_label: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # ── Pre-approval & referral ───────────────────────────────────────────────
    pre_approval_status: Mapped[PreApprovalStatus | None] = mapped_column(
        SAEnum(PreApprovalStatus, name="pre_approval_status", create_type=False),
        nullable=True,
    )
    pre_approval_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    pre_approval_expiry: Mapped[date | None] = mapped_column(Date, nullable=True)
    referral_source: Mapped[str | None] = mapped_column(String(255), nullable=True)
