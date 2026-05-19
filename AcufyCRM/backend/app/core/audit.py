"""Audit log writer — creates AuditLog rows in the current DB session."""
from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditLog


async def write_audit(
    session: AsyncSession,
    *,
    team_id: UUID,
    user_id: UUID | None,
    entity_type: str,
    entity_id: UUID,
    action: str,
    old_value: dict[str, Any] | None = None,
    new_value: dict[str, Any] | None = None,
    ip_address: str | None = None,
    agent_run_id: UUID | None = None,
) -> None:
    """Append an immutable AuditLog row (same session / transaction as the operation)."""
    log = AuditLog(
        team_id=team_id,
        user_id=user_id,
        agent_run_id=agent_run_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        old_value=old_value,
        new_value=new_value,
        ip_address=ip_address,
    )
    session.add(log)
