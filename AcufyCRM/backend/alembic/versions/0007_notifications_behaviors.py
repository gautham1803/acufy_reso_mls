"""Notifications table + managed_cities on users.

Revision ID: 0007
Revises: 0006
"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from alembic import op

revision: str = "0007"
down_revision: Union[str, None] = "0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── notifications table ────────────────────────────────────────────────────
    op.create_table(
        "notifications",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("team_id", postgresql.UUID(as_uuid=False), nullable=False, index=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=False), nullable=False, index=True),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("body", sa.Text, nullable=True),
        sa.Column("notification_type", sa.String(50), nullable=False, server_default="info"),
        sa.Column("priority", sa.String(20), nullable=False, server_default="normal"),
        sa.Column("contact_id", postgresql.UUID(as_uuid=False), nullable=True),
        sa.Column("metadata", postgresql.JSONB, nullable=False, server_default="{}"),
        sa.Column("read", sa.Boolean, nullable=False, server_default="false"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_index("ix_notifications_user_read", "notifications", ["user_id", "read"])

    # ── managed_cities on users ────────────────────────────────────────────────
    op.add_column(
        "users",
        sa.Column(
            "managed_cities",
            postgresql.ARRAY(sa.Text),
            nullable=True,
            server_default=None,
            comment="Lowercase city names this agent manages (e.g. ['chicago']). NULL = all cities.",
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "managed_cities")
    op.drop_index("ix_notifications_user_read", table_name="notifications")
    op.drop_table("notifications")
