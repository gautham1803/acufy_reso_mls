"""Team model."""
from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, Text, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import TimestampMixin

_DEFAULT_PIPELINE_STAGES = (
    '[{"name":"New","position":1,"probability":10,"color":"#94a3b8"},'
    '{"name":"Qualifying","position":2,"probability":25,"color":"#f59e0b"},'
    '{"name":"Qualified","position":3,"probability":50,"color":"#3b82f6"},'
    '{"name":"Proposal","position":4,"probability":75,"color":"#8b5cf6"},'
    '{"name":"Won","position":5,"probability":100,"is_won":true,"color":"#10b981"},'
    '{"name":"Lost","position":6,"probability":0,"is_lost":true,"color":"#ef4444"}]'
)


class Team(Base, TimestampMixin):
    __tablename__ = "teams"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), nullable=False, server_default="UTC")
    default_currency: Mapped[str] = mapped_column(String(3), nullable=False, server_default="USD")
    company_signature_block: Mapped[str | None] = mapped_column(Text, nullable=True)
    active_rule_packs: Mapped[list[str]] = mapped_column(
        ARRAY(Text),
        server_default=text("ARRAY['universal']::text[]"),
        nullable=False,
    )
    pipeline_stages: Mapped[list[dict]] = mapped_column(  # type: ignore[type-arg]
        JSONB,
        server_default=text(f"'{_DEFAULT_PIPELINE_STAGES}'::jsonb"),
        nullable=False,
    )
