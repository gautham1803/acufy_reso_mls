"""Activity service."""
from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import write_audit
from app.core.pagination import PageResult, clamp_limit, encode_cursor
from app.models.activity import Activity
from app.schemas.activities import ActivityCreate, ActivityUpdate


def _base_q(team_id: UUID):
    return select(Activity).where(Activity.team_id == team_id, Activity.deleted_at.is_(None))


async def list_activities(
    session: AsyncSession,
    team_id: UUID,
    *,
    cursor: str | None,
    limit: int,
    sort_by: str,
    sort_dir: str,
    contact_id: UUID | None,
    account_id: UUID | None,
    deal_id: UUID | None,
    activity_type: str | None,
) -> PageResult:
    from app.core.pagination import decode_cursor
    from sqlalchemy import or_
    limit = clamp_limit(limit)
    col = getattr(Activity, sort_by, None) or Activity.occurred_at
    order = col.desc() if sort_dir == "desc" else col.asc()
    stmt = _base_q(team_id)
    if contact_id:
        stmt = stmt.where(Activity.contact_id == contact_id)
    if account_id:
        stmt = stmt.where(Activity.account_id == account_id)
    if deal_id:
        stmt = stmt.where(Activity.deal_id == deal_id)
    if activity_type:
        from app.models.activity import ActivityType
        stmt = stmt.where(Activity.type == ActivityType(activity_type))
    if cursor:
        sort_val, last_id = decode_cursor(cursor)
        if sort_dir == "desc":
            stmt = stmt.where(or_(col < sort_val, (col == sort_val) & (Activity.id < last_id)))
        else:
            stmt = stmt.where(or_(col > sort_val, (col == sort_val) & (Activity.id > last_id)))
    stmt = stmt.order_by(order, Activity.id).limit(limit + 1)
    rows = (await session.execute(stmt)).scalars().all()
    has_more = len(rows) > limit
    page = list(rows[:limit])
    next_cursor = encode_cursor(getattr(page[-1], sort_by, page[-1].occurred_at), page[-1].id) if has_more and page else None
    return PageResult(items=page, next_cursor=next_cursor, has_more=has_more)


async def create_activity(
    session: AsyncSession, team_id: UUID, user_id: UUID, data: ActivityCreate
) -> Activity:
    act = Activity(
        team_id=team_id,
        user_id=user_id,
        type=data.type,
        subject=data.subject,
        body=data.body,
        occurred_at=data.occurred_at,
        contact_id=data.contact_id,
        account_id=data.account_id,
        deal_id=data.deal_id,
        metadata_=data.metadata,
    )
    session.add(act)
    await session.flush()
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="activity",
                      entity_id=act.id, action="create", new_value=data.model_dump(mode="json"))
    await session.commit()
    await session.refresh(act)
    return act


async def get_activity(session: AsyncSession, team_id: UUID, activity_id: UUID) -> Activity:
    a = (await session.execute(_base_q(team_id).where(Activity.id == activity_id))).scalar_one_or_none()
    if a is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Activity not found")
    return a


async def update_activity(
    session: AsyncSession, team_id: UUID, user_id: UUID, activity_id: UUID, data: ActivityUpdate
) -> Activity:
    act = await get_activity(session, team_id, activity_id)
    if data.subject is not None:
        act.subject = data.subject
    if data.body is not None:
        act.body = data.body
    if data.occurred_at is not None:
        act.occurred_at = data.occurred_at
    if data.metadata is not None:
        act.metadata_ = data.metadata
    act.updated_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="activity",
                      entity_id=act.id, action="update", new_value=data.model_dump(exclude_unset=True, mode="json"))
    await session.commit()
    await session.refresh(act)
    return act

async def delete_activity(session: AsyncSession, team_id: UUID, activity_id: UUID) -> None:
    act = await get_activity(session, team_id, activity_id)
    await session.delete(act)
    await session.commit()
