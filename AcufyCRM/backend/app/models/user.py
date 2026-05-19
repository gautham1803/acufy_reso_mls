"""User and UserCalendarIntegration models."""
from __future__ import annotations

import enum
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, Enum as SAEnum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import TimestampMixin


class UserRole(str, enum.Enum):
    admin = "admin"
    manager = "manager"
    rep = "rep"


class AgentType(str, enum.Enum):
    freelance = "freelance"
    team_agent = "team_agent"
    broker_admin = "broker_admin"


class CalendarProviderEnum(str, enum.Enum):
    google = "google"
    microsoft = "microsoft"


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    team_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("teams.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    auth0_sub: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(320), nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, name="user_role", create_type=False),
        nullable=False,
        default=UserRole.rep,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    agent_type: Mapped[AgentType | None] = mapped_column(
        SAEnum(AgentType, name="agent_type", create_type=False),
        nullable=True,
    )
    # Lowercase city names this agent manages, e.g. ["chicago"]. NULL = receives all.
    managed_cities: Mapped[list[str] | None] = mapped_column(ARRAY(Text), nullable=True)


class UserCalendarIntegration(Base, TimestampMixin):
    __tablename__ = "user_calendar_integrations"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    provider: Mapped[CalendarProviderEnum] = mapped_column(
        SAEnum(CalendarProviderEnum, name="calendar_provider_enum", create_type=False),
        nullable=False,
    )
    # Tokens stored encrypted via Fernet (TOKEN_ENCRYPTION_KEY)
    access_token_encrypted: Mapped[str] = mapped_column(Text, nullable=False)
    refresh_token_encrypted: Mapped[str] = mapped_column(Text, nullable=False)
    token_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    scopes: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, default=list)
