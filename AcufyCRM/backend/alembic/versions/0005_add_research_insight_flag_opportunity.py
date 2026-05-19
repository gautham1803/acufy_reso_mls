"""Add research_insight and flag_opportunity to approval_action_type enum.

Revision ID: 0005
Revises: 0004
Create Date: 2026-04-24 00:00:00.000000

"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0005"
down_revision: Union[str, None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    conn.execute(sa.text(
        "ALTER TYPE approval_action_type ADD VALUE IF NOT EXISTS 'research_insight'"
    ))
    conn.execute(sa.text(
        "ALTER TYPE approval_action_type ADD VALUE IF NOT EXISTS 'flag_opportunity'"
    ))


def downgrade() -> None:
    # PostgreSQL does not support removing enum values — downgrade is intentionally a no-op.
    pass
