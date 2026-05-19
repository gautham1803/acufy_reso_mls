"""Agent run, task, and approval models."""
from __future__ import annotations

import enum
from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Numeric, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import TenantMixin, TimestampMixin


class AgentRunStatus(str, enum.Enum):
    running = "running"
    awaiting_approval = "awaiting_approval"
    complete = "complete"
    failed = "failed"
    cancelled = "cancelled"


class AgentTaskStatus(str, enum.Enum):
    running = "running"
    complete = "complete"
    failed = "failed"


class ApprovalActionType(str, enum.Enum):
    send_email = "send_email"
    send_sms = "send_sms"
    send_nurture = "send_nurture"   # dual-channel: email + SMS, user picks one
    calendar_event = "calendar_event"
    proposal_draft = "proposal_draft"
    advance_deal = "advance_deal"
    research_insight = "research_insight"
    flag_opportunity = "flag_opportunity"


class ApprovalStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    expired = "expired"


class AgentRun(Base, TenantMixin):
    __tablename__ = "agent_runs"

    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    goal: Mapped[str] = mapped_column(Text, nullable=False)
    context: Mapped[dict] = mapped_column(  # type: ignore[type-arg]
        JSONB, server_default=text("'{}'::jsonb"), nullable=False
    )
    status: Mapped[AgentRunStatus] = mapped_column(
        SAEnum(AgentRunStatus, name="agent_run_status", create_type=False),
        nullable=False,
        default=AgentRunStatus.running,
    )
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    total_cost_usd: Mapped[Decimal] = mapped_column(
        Numeric(12, 6), nullable=False, server_default="0"
    )


class AgentTask(Base, TimestampMixin):
    """Individual agent step within a run."""
    __tablename__ = "agent_tasks"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    team_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    run_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("agent_runs.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    agent_name: Mapped[str] = mapped_column(String(100), nullable=False)
    input: Mapped[dict] = mapped_column(JSONB, server_default=text("'{}'::jsonb"), nullable=False)  # type: ignore[type-arg]
    output: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # type: ignore[type-arg]
    tool_calls: Mapped[list] = mapped_column(JSONB, server_default=text("'[]'::jsonb"), nullable=False)  # type: ignore[type-arg]
    status: Mapped[AgentTaskStatus] = mapped_column(
        SAEnum(AgentTaskStatus, name="agent_task_status", create_type=False),
        nullable=False, default=AgentTaskStatus.running,
    )
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cost_usd: Mapped[Decimal] = mapped_column(Numeric(12, 6), nullable=False, server_default="0")


class AgentApproval(Base, TenantMixin):
    __tablename__ = "agent_approvals"

    run_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("agent_runs.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    agent_name: Mapped[str] = mapped_column(String(100), nullable=False)
    action_type: Mapped[ApprovalActionType] = mapped_column(
        SAEnum(ApprovalActionType, name="approval_action_type", create_type=False),
        nullable=False,
    )
    draft_content: Mapped[dict] = mapped_column(JSONB, nullable=False)  # type: ignore[type-arg]
    agent_reasoning: Mapped[str] = mapped_column(Text, nullable=False)
    compliance_results: Mapped[dict] = mapped_column(  # type: ignore[type-arg]
        JSONB, server_default=text("'{}'::jsonb"), nullable=False
    )
    status: Mapped[ApprovalStatus] = mapped_column(
        SAEnum(ApprovalStatus, name="approval_status", create_type=False),
        nullable=False, default=ApprovalStatus.pending,
    )
    decided_by: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    human_edits: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # type: ignore[type-arg]
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
