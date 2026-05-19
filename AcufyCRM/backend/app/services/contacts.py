"""Contact service — CRUD, convert, lead management."""
from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

import structlog
from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import write_audit
from app.core.pagination import PageResult, clamp_limit, encode_cursor
from app.models.activity import Activity
from app.models.contact import Contact, ContactStage
from app.models.deal import Deal
from app.schemas.contacts import ContactCreate, ContactConvertRequest, ContactUpdate

logger: structlog.BoundLogger = structlog.get_logger(__name__)


def _base_q(team_id: UUID):
    return select(Contact).where(
        Contact.team_id == team_id,
        Contact.deleted_at.is_(None),
    )


async def list_contacts(
    session: AsyncSession,
    team_id: UUID,
    *,
    cursor: str | None,
    limit: int,
    sort_by: str,
    sort_dir: str,
    stage: ContactStage | None,
    account_id: UUID | None,
    consent_sms: bool | None,
    consent_email: bool | None,
    owner_user_id: UUID | None,
    q: str | None,
) -> PageResult:
    from app.core.pagination import decode_cursor
    limit = clamp_limit(limit)
    col = getattr(Contact, sort_by, None) or Contact.created_at
    order = col.desc() if sort_dir == "desc" else col.asc()

    stmt = _base_q(team_id)
    if stage:
        stmt = stmt.where(Contact.stage == stage)
    if account_id:
        stmt = stmt.where(Contact.account_id == account_id)
    if consent_sms is not None:
        stmt = stmt.where(Contact.consent_sms == consent_sms)
    if consent_email is not None:
        stmt = stmt.where(Contact.consent_email == consent_email)
    if owner_user_id:
        stmt = stmt.where(Contact.owner_user_id == owner_user_id)
    if q:
        stmt = stmt.where(
            or_(
                Contact.first_name.ilike(f"%{q}%"),
                Contact.last_name.ilike(f"%{q}%"),
                Contact.email.ilike(f"%{q}%"),
            )
        )
    if cursor:
        sort_val, last_id = decode_cursor(cursor)
        if sort_dir == "desc":
            stmt = stmt.where(or_(col < sort_val, (col == sort_val) & (Contact.id < last_id)))
        else:
            stmt = stmt.where(or_(col > sort_val, (col == sort_val) & (Contact.id > last_id)))

    stmt = stmt.order_by(order, Contact.id).limit(limit + 1)
    rows = (await session.execute(stmt)).scalars().all()
    has_more = len(rows) > limit
    page = list(rows[:limit])
    next_cursor = encode_cursor(getattr(page[-1], sort_by, page[-1].created_at), page[-1].id) if has_more and page else None
    return PageResult(items=page, next_cursor=next_cursor, has_more=has_more)


async def create_contact(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    data: ContactCreate,
) -> Contact:
    contact = Contact(team_id=team_id, **data.model_dump())
    session.add(contact)
    await session.flush()
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="contact",
                      entity_id=contact.id, action="create", new_value=data.model_dump(mode="json"))
    await session.commit()
    await session.refresh(contact)

    # Trigger immediate lead qualification in the background
    try:
        from app.core.queue import enqueue_job
        await enqueue_job("qualify_new_lead", str(contact.id), str(team_id))
        logger.info("qualify_new_lead.enqueued", contact_id=str(contact.id))
    except Exception as exc:
        logger.warning("qualify_new_lead.enqueue_failed", error=str(exc))

    return contact


async def get_contact(session: AsyncSession, team_id: UUID, contact_id: UUID) -> Contact:
    c = (await session.execute(_base_q(team_id).where(Contact.id == contact_id))).scalar_one_or_none()
    if c is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return c


async def update_contact(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    contact_id: UUID,
    data: ContactUpdate,
) -> Contact:
    contact = await get_contact(session, team_id, contact_id)
    old = {c.key: str(getattr(contact, c.key)) for c in contact.__table__.columns}
    for field, val in data.model_dump(exclude_unset=True).items():
        setattr(contact, field, val)
    contact.updated_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="contact",
                      entity_id=contact.id, action="update", old_value=old,
                      new_value=data.model_dump(exclude_unset=True, mode="json"))
    await session.commit()
    await session.refresh(contact)
    return contact


async def delete_contact(session: AsyncSession, team_id: UUID, user_id: UUID, contact_id: UUID) -> None:
    contact = await get_contact(session, team_id, contact_id)
    contact.deleted_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="contact",
                      entity_id=contact.id, action="delete")
    await session.commit()


async def convert_contact(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    contact_id: UUID,
    data: ContactConvertRequest,
) -> Contact:
    contact = await get_contact(session, team_id, contact_id)
    old_stage = contact.stage
    contact.stage = data.stage
    if data.account_id:
        contact.account_id = data.account_id
    contact.updated_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="contact",
                      entity_id=contact.id, action="stage_change",
                      old_value={"stage": old_stage}, new_value={"stage": data.stage})
    await session.commit()
    await session.refresh(contact)
    return contact


async def get_contact_activities(
    session: AsyncSession, team_id: UUID, contact_id: UUID, *, limit: int = 50
) -> list[Activity]:
    stmt = (
        select(Activity)
        .where(Activity.team_id == team_id, Activity.contact_id == contact_id, Activity.deleted_at.is_(None))
        .order_by(Activity.occurred_at.desc())
        .limit(limit)
    )
    return list((await session.execute(stmt)).scalars().all())


async def get_contact_deals(
    session: AsyncSession, team_id: UUID, contact_id: UUID, *, limit: int = 50
) -> list[Deal]:
    stmt = (
        select(Deal)
        .where(Deal.team_id == team_id, Deal.contact_id == contact_id, Deal.deleted_at.is_(None))
        .order_by(Deal.created_at.desc())
        .limit(limit)
    )
    return list((await session.execute(stmt)).scalars().all())
