"""Notification model — in-app alerts for agents."""
from __future__ import annotations

from uuid import uuid4

from sqlalchemy import Boolean, DateTime, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import TimestampMixin


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"
    __table_args__ = {"schema": "crm"}

    id: Mapped[str] = mapped_column(PGUUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    team_id: Mapped[str] = mapped_column(PGUUID(as_uuid=False), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(PGUUID(as_uuid=False), nullable=False, index=True)

    title: Mapped[str] = mapped_column(String(500), nullable=False)
    body: Mapped[str | None] = mapped_column(Text, nullable=True)

    # "info" | "lead" | "behavior" | "alert"
    notification_type: Mapped[str] = mapped_column(String(50), nullable=False, default="info")
    # "normal" | "high"
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="normal")

    # Optional link back to a CRM contact
    contact_id: Mapped[str | None] = mapped_column(PGUUID(as_uuid=False), nullable=True)

    # Rich metadata: city, address, price, event_type, user_email, user_name, listing_id, etc.
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, nullable=False, default=dict)

    read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
