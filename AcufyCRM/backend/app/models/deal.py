"""Deal, DealStage, DealContactRole, DealLineItem, and DealChecklistItem models."""
from __future__ import annotations

import enum
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import TenantMixin, TimestampMixin


class DealContactRole(str, enum.Enum):
    decision_maker = "decision_maker"
    champion = "champion"
    influencer = "influencer"
    blocker = "blocker"
    end_user = "end_user"


class DealStage(Base, TenantMixin):
    __tablename__ = "deal_stages"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    probability: Mapped[int] = mapped_column(Integer, nullable=False, default=50)
    is_won: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_lost: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    color: Mapped[str] = mapped_column(String(7), nullable=False, default="#94a3b8")


class Deal(Base, TenantMixin):
    __tablename__ = "deals"
    __table_args__ = (
        CheckConstraint(
            "contact_id IS NOT NULL OR account_id IS NOT NULL",
            name="ck_deals_contact_or_account",
        ),
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, server_default="USD")
    expected_close_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    probability: Mapped[int | None] = mapped_column(Integer, nullable=True)
    stage_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("deal_stages.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    contact_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("contacts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    account_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    owner_user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    custom_fields: Mapped[dict] = mapped_column(  # type: ignore[type-arg]
        JSONB, server_default=text("'{}'::jsonb"), nullable=False
    )

    # ── Real estate extensions ─────────────────────────────────────────────────
    property_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("properties.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    property_label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    sale_price: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    mortgage_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    mortgage_term_years: Mapped[int | None] = mapped_column(Integer, nullable=True)
    mortgage_rate: Mapped[Decimal | None] = mapped_column(Numeric(7, 4), nullable=True)
    closing_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    closing_costs: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)

    # ── Commission ────────────────────────────────────────────────────────────
    commission_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4), nullable=False, server_default="0.0250"
    )
    commission_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)


class DealContactAssociation(Base, TenantMixin):
    """B2B stakeholder mapping — who is involved in a deal and in what role."""
    __tablename__ = "deal_contact_roles"
    __table_args__ = (
        UniqueConstraint("deal_id", "contact_id", name="uq_deal_contact"),
        {"extend_existing": True},
    )

    deal_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("deals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    contact_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("contacts.id", ondelete="CASCADE"),
        nullable=False,
    )
    role: Mapped[DealContactRole] = mapped_column(
        SAEnum(DealContactRole, name="deal_contact_role", create_type=False),
        nullable=False,
    )


class DealLineItem(Base, TenantMixin):
    __tablename__ = "deal_line_items"

    deal_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("deals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    product_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
    )
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    discount_pct: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), nullable=False, server_default="0"
    )
    total: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)


class DealChecklistItem(Base, TenantMixin):
    """One task in the transaction checklist for a specific deal.

    Items are auto-generated when a deal enters a new pipeline stage.
    """
    __tablename__ = "deal_checklist_items"

    deal_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("deals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    stage_name: Mapped[str] = mapped_column(String(100), nullable=False)
    task_name: Mapped[str] = mapped_column(String(255), nullable=False)
    task_order: Mapped[int] = mapped_column(Integer, nullable=False, server_default="1")
    is_required: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="true")
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_by_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
