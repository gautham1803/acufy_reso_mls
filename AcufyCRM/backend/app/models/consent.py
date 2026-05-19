"""ConsentRecord model — immutable audit log of consent events."""
from __future__ import annotations

import enum
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, String, Text, text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class ConsentType(str, enum.Enum):
    sms = "sms"
    email = "email"
    gdpr = "gdpr"


class ConsentAction(str, enum.Enum):
    grant = "grant"
    revoke = "revoke"


class ConsentRecord(Base):
    """Immutable consent event log — no update or delete permitted at ORM level."""
    __tablename__ = "consent_records"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    team_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("teams.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    contact_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("contacts.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    type: Mapped[ConsentType] = mapped_column(
        SAEnum(ConsentType, name="consent_type", create_type=False),
        nullable=False,
    )
    action: Mapped[ConsentAction] = mapped_column(
        SAEnum(ConsentAction, name="consent_action", create_type=False),
        nullable=False,
    )
    source: Mapped[str] = mapped_column(Text, nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=text("CURRENT_TIMESTAMP"),
        nullable=False,
    )
