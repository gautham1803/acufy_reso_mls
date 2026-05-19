"""Consent service — grant/revoke + webhook processing."""
from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.consent import ConsentAction, ConsentRecord, ConsentType
from app.models.contact import Contact
from app.schemas.consent_schemas import ConsentGrant, ConsentRevoke, ConsentRecordOut


async def _get_contact(session: AsyncSession, team_id: UUID, contact_id: UUID) -> Contact:
    c = (await session.execute(
        select(Contact).where(Contact.id == contact_id, Contact.team_id == team_id,
                              Contact.deleted_at.is_(None))
    )).scalar_one_or_none()
    if c is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return c


async def grant_consent(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    data: ConsentGrant,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> ConsentRecordOut:
    contact = await _get_contact(session, team_id, data.contact_id)
    record = ConsentRecord(
        team_id=team_id,
        contact_id=data.contact_id,
        type=data.type,
        action=ConsentAction.grant,
        source=data.source,
        ip_address=data.ip_address or ip_address,
        user_agent=data.user_agent or user_agent,
    )
    session.add(record)
    # Update contact consent flags
    if data.type == ConsentType.sms:
        contact.consent_sms = True
    elif data.type == ConsentType.email:
        contact.consent_email = True
    contact.consent_timestamp = datetime.now(UTC)
    contact.unsubscribed_at = None
    await session.commit()
    await session.refresh(record)
    return ConsentRecordOut.model_validate(record)


async def revoke_consent(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    data: ConsentRevoke,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> ConsentRecordOut:
    contact = await _get_contact(session, team_id, data.contact_id)
    record = ConsentRecord(
        team_id=team_id,
        contact_id=data.contact_id,
        type=data.type,
        action=ConsentAction.revoke,
        source=data.source,
        ip_address=data.ip_address or ip_address,
        user_agent=data.user_agent or user_agent,
    )
    session.add(record)
    if data.type == ConsentType.sms:
        contact.consent_sms = False
    elif data.type == ConsentType.email:
        contact.consent_email = False
    contact.unsubscribed_at = datetime.now(UTC)
    await session.commit()
    await session.refresh(record)
    return ConsentRecordOut.model_validate(record)


async def get_consent_history(
    session: AsyncSession, team_id: UUID, contact_id: UUID, *, limit: int = 100
) -> list[ConsentRecordOut]:
    rows = (await session.execute(
        select(ConsentRecord)
        .where(ConsentRecord.team_id == team_id, ConsentRecord.contact_id == contact_id)
        .order_by(ConsentRecord.created_at.desc())
        .limit(limit)
    )).scalars().all()
    return [ConsentRecordOut.model_validate(r) for r in rows]


async def process_twilio_inbound(
    session: AsyncSession,
    body: str,
    from_number: str,
    to_number: str,
    team_id: UUID | None = None,
) -> dict:
    """Handle inbound Twilio SMS: STOP → revoke, HELP → log, else → record activity."""
    word = body.strip().upper()

    if team_id is None:
        return {"status": "no_team"}

    contact = (await session.execute(
        select(Contact).where(
            Contact.team_id == team_id,
            Contact.phone == from_number,
            Contact.deleted_at.is_(None),
        )
    )).scalar_one_or_none()

    if not contact:
        return {"status": "contact_not_found", "from": from_number}

    if word == "STOP":
        record = ConsentRecord(
            team_id=team_id,
            contact_id=contact.id,
            type=ConsentType.sms,
            action=ConsentAction.revoke,
            source="twilio_inbound_stop",
        )
        session.add(record)
        contact.consent_sms = False
        contact.unsubscribed_at = datetime.now(UTC)
        await session.commit()
        return {"status": "unsubscribed", "contact_id": str(contact.id)}
    elif word in ("UNSTOP", "START", "YES"):
        record = ConsentRecord(
            team_id=team_id,
            contact_id=contact.id,
            type=ConsentType.sms,
            action=ConsentAction.grant,
            source="twilio_inbound_opt_in",
        )
        session.add(record)
        contact.consent_sms = True
        contact.unsubscribed_at = None
        await session.commit()
        return {"status": "resubscribed", "contact_id": str(contact.id)}

    return {"status": "received", "contact_id": str(contact.id)}
