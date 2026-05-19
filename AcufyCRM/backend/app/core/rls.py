"""Row-Level Security — sets PostgreSQL session variable for team isolation."""
from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def set_rls_team(session: AsyncSession, team_id: str) -> None:
    """Execute SET LOCAL to scope the session to a specific team.

    PostgreSQL RLS policies reference ``app.current_team_id``.
    Call immediately after obtaining a session, before any queries.
    """
    await session.execute(
        text("SET LOCAL app.current_team_id = :team_id"),
        {"team_id": team_id},
    )


    @event.listens_for(AsyncSession, "after_transaction_create")  # type: ignore[misc]
    def _on_transaction_create(session: AsyncSession, transaction: object) -> None:  # noqa: ARG001
        # Intentionally left as a hook — RLS is set per-request in the auth dependency
        pass
