"""Account service — CRUD, merge, 360° view."""
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

import structlog
from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import write_audit
from app.core.pagination import PageResult, clamp_limit, encode_cursor
from app.models.account import Account
from app.models.activity import Activity
from app.models.contact import Contact
from app.models.deal import Deal
from app.schemas.accounts import AccountCreate, AccountUpdate

logger: structlog.BoundLogger = structlog.get_logger(__name__)


def _base_q(team_id: UUID):
    return select(Account).where(
        Account.team_id == team_id,
        Account.deleted_at.is_(None),
    )


async def list_accounts(
    session: AsyncSession,
    team_id: UUID,
    *,
    cursor: str | None,
    limit: int,
    sort_by: str,
    sort_dir: str,
    industry: str | None,
    owner_user_id: UUID | None,
    q: str | None,
) -> PageResult:
    from app.core.pagination import decode_cursor
    limit = clamp_limit(limit)
    col = getattr(Account, sort_by, None) or Account.created_at
    order = col.desc() if sort_dir == "desc" else col.asc()

    stmt = _base_q(team_id)
    if industry:
        stmt = stmt.where(Account.industry.ilike(f"%{industry}%"))
    if owner_user_id:
        stmt = stmt.where(Account.owner_user_id == owner_user_id)
    if q:
        stmt = stmt.where(
            or_(
                Account.name.ilike(f"%{q}%"),
                Account.domain.ilike(f"%{q}%"),
            )
        )
    if cursor:
        sort_val, last_id = decode_cursor(cursor)
        if sort_dir == "desc":
            stmt = stmt.where(
                or_(
                    col < sort_val,
                    (col == sort_val) & (Account.id < last_id),
                )
            )
        else:
            stmt = stmt.where(
                or_(
                    col > sort_val,
                    (col == sort_val) & (Account.id > last_id),
                )
            )

    stmt = stmt.order_by(order, Account.id).limit(limit + 1)
    rows = (await session.execute(stmt)).scalars().all()
    has_more = len(rows) > limit
    page = list(rows[:limit])
    next_cursor = encode_cursor(getattr(page[-1], sort_by, page[-1].created_at), page[-1].id) if has_more and page else None
    return PageResult(items=page, next_cursor=next_cursor, has_more=has_more)


async def create_account(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    data: AccountCreate,
) -> Account:
    acc = Account(
        team_id=team_id,
        **data.model_dump(exclude_none=False),
    )
    session.add(acc)
    await session.flush()
    await write_audit(
        session,
        team_id=team_id,
        user_id=user_id,
        entity_type="account",
        entity_id=acc.id,
        action="create",
        new_value=data.model_dump(mode="json"),
    )
    await session.commit()
    await session.refresh(acc)
    return acc


async def get_account(session: AsyncSession, team_id: UUID, account_id: UUID) -> Account:
    acc = (
        await session.execute(_base_q(team_id).where(Account.id == account_id))
    ).scalar_one_or_none()
    if acc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Account not found")
    return acc


async def update_account(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    account_id: UUID,
    data: AccountUpdate,
) -> Account:
    acc = await get_account(session, team_id, account_id)
    old = {c.key: getattr(acc, c.key) for c in acc.__table__.columns}
    for field, val in data.model_dump(exclude_unset=True).items():
        setattr(acc, field, val)
    acc.updated_at = datetime.now(UTC)
    await write_audit(
        session,
        team_id=team_id,
        user_id=user_id,
        entity_type="account",
        entity_id=acc.id,
        action="update",
        old_value=old,
        new_value=data.model_dump(exclude_unset=True, mode="json"),
    )
    await session.commit()
    await session.refresh(acc)
    return acc


async def delete_account(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    account_id: UUID,
) -> None:
    acc = await get_account(session, team_id, account_id)
    acc.deleted_at = datetime.now(UTC)
    await write_audit(
        session,
        team_id=team_id,
        user_id=user_id,
        entity_type="account",
        entity_id=acc.id,
        action="delete",
    )
    await session.commit()


async def get_account_contacts(
    session: AsyncSession, team_id: UUID, account_id: UUID, *, limit: int = 50
) -> list[Contact]:
    stmt = (
        select(Contact)
        .where(
            Contact.team_id == team_id,
            Contact.account_id == account_id,
            Contact.deleted_at.is_(None),
        )
        .order_by(Contact.created_at.desc())
        .limit(limit)
    )
    return list((await session.execute(stmt)).scalars().all())


async def get_account_deals(
    session: AsyncSession, team_id: UUID, account_id: UUID, *, limit: int = 50
) -> list[Deal]:
    stmt = (
        select(Deal)
        .where(
            Deal.team_id == team_id,
            Deal.account_id == account_id,
            Deal.deleted_at.is_(None),
        )
        .order_by(Deal.created_at.desc())
        .limit(limit)
    )
    return list((await session.execute(stmt)).scalars().all())


async def get_account_activities(
    session: AsyncSession, team_id: UUID, account_id: UUID, *, limit: int = 50
) -> list[Activity]:
    stmt = (
        select(Activity)
        .where(
            Activity.team_id == team_id,
            Activity.account_id == account_id,
            Activity.deleted_at.is_(None),
        )
        .order_by(Activity.occurred_at.desc())
        .limit(limit)
    )
    return list((await session.execute(stmt)).scalars().all())


async def merge_accounts(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    winner_id: UUID,
    loser_id: UUID,
) -> Account:
    """Merge loser into winner: re-parent children, soft-delete loser."""
    if winner_id == loser_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Cannot merge account with itself")
    winner = await get_account(session, team_id, winner_id)
    loser = await get_account(session, team_id, loser_id)

    # Re-parent contacts
    contacts = (
        await session.execute(
            select(Contact).where(Contact.account_id == loser_id, Contact.deleted_at.is_(None))
        )
    ).scalars().all()
    for c in contacts:
        c.account_id = winner_id

    # Re-parent deals
    deals = (
        await session.execute(
            select(Deal).where(Deal.account_id == loser_id, Deal.deleted_at.is_(None))
        )
    ).scalars().all()
    for d in deals:
        d.account_id = winner_id

    # Re-parent activities
    activities = (
        await session.execute(
            select(Activity).where(Activity.account_id == loser_id)
        )
    ).scalars().all()
    for a in activities:
        a.account_id = winner_id

    loser.deleted_at = datetime.now(UTC)
    await write_audit(
        session,
        team_id=team_id,
        user_id=user_id,
        entity_type="account",
        entity_id=winner_id,
        action="merge",
        old_value={"loser_id": str(loser_id)},
        new_value={"winner_id": str(winner_id)},
    )
    await session.commit()
    await session.refresh(winner)
    return winner
