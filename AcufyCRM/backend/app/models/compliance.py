"""ComplianceCheck model."""
from __future__ import annotations

import enum
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, String, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class ComplianceResult(str, enum.Enum):
    pass_ = "pass"
    fail = "fail"
    soft_block = "soft_block"


class ComplianceCheck(Base):
    __tablename__ = "compliance_checks"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    team_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    run_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("agent_runs.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    approval_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("agent_approvals.id", ondelete="SET NULL"),
        nullable=True,
    )
    rule_pack_id: Mapped[str] = mapped_column(String(100), nullable=False)
    rule_pack_version: Mapped[str] = mapped_column(String(50), nullable=False)
    rule_id: Mapped[str] = mapped_column(String(100), nullable=False)
    rule_version: Mapped[str] = mapped_column(String(50), nullable=False)
    result: Mapped[ComplianceResult] = mapped_column(
        SAEnum(ComplianceResult, name="compliance_result", create_type=False),
        nullable=False,
    )
    details: Mapped[dict] = mapped_column(  # type: ignore[type-arg]
        JSONB, server_default=text("'{}'::jsonb"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=text("CURRENT_TIMESTAMP"),
        nullable=False,
    )
