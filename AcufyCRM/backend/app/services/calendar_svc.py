"""Calendar service — OAuth token management + event CRUD via provider."""
from __future__ import annotations

import os
import secrets
from datetime import datetime
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.user import CalendarProviderEnum, UserCalendarIntegration
from app.providers.factory import get_calendar_provider
from app.schemas.calendar_schemas import (
    CalendarAuthUrl,
    CalendarEventCreate,
    CalendarEventOut,
    CalendarEventUpdate,
    CalendarIntegrationOut,
    TimeSlotOut,
)


def _fernet():
    from cryptography.fernet import Fernet
    key = settings.token_encryption_key
    if not key:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail="Calendar token encryption not configured")
    return Fernet(key.encode() if isinstance(key, str) else key)


def _encrypt(value: str) -> str:
    return _fernet().encrypt(value.encode()).decode()


def _decrypt(value: str) -> str:
    return _fernet().decrypt(value.encode()).decode()


async def _get_integration(
    session: AsyncSession, user_id: UUID, provider: CalendarProviderEnum
) -> UserCalendarIntegration:
    row = (await session.execute(
        select(UserCalendarIntegration).where(
            UserCalendarIntegration.user_id == user_id,
            UserCalendarIntegration.provider == provider,
        )
    )).scalar_one_or_none()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            detail=f"No {provider.value} integration found. Please connect first.")
    return row


async def get_auth_url(provider_name: str, user_id: UUID) -> CalendarAuthUrl:
    cal = get_calendar_provider()
    if provider_name not in ("google", "microsoft"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Unsupported provider")
    state = f"{user_id}:{secrets.token_urlsafe(16)}"
    url = await cal.get_auth_url(state=state)
    return CalendarAuthUrl(url=url, state=state)


async def handle_callback(
    session: AsyncSession, provider_name: str, user_id: UUID, code: str
) -> CalendarIntegrationOut:
    cal = get_calendar_provider()
    token_data = await cal.exchange_code(code)

    provider = CalendarProviderEnum(provider_name)
    # Upsert integration
    existing = (await session.execute(
        select(UserCalendarIntegration).where(
            UserCalendarIntegration.user_id == user_id,
            UserCalendarIntegration.provider == provider,
        )
    )).scalar_one_or_none()

    access_token = token_data.get("access_token", "")
    refresh_token = token_data.get("refresh_token", "")
    expires_at = token_data.get("expires_at")

    if existing:
        existing.access_token_encrypted = _encrypt(access_token)
        if refresh_token:
            existing.refresh_token_encrypted = _encrypt(refresh_token)
        existing.token_expires_at = expires_at
    else:
        integration = UserCalendarIntegration(
            user_id=user_id,
            provider=provider,
            access_token_encrypted=_encrypt(access_token),
            refresh_token_encrypted=_encrypt(refresh_token or ""),
            token_expires_at=expires_at,
            scopes=token_data.get("scope", "").split(),
        )
        session.add(integration)
        existing = integration

    await session.commit()
    await session.refresh(existing)
    return CalendarIntegrationOut.model_validate(existing)


async def disconnect_calendar(
    session: AsyncSession, user_id: UUID, provider_name: str
) -> None:
    provider = CalendarProviderEnum(provider_name)
    integration = await _get_integration(session, user_id, provider)
    await session.delete(integration)
    await session.commit()


async def list_calendar_events(
    session: AsyncSession, user_id: UUID, start: datetime, end: datetime
) -> list[CalendarEventOut]:
    from app.core.config import settings as s
    provider = CalendarProviderEnum(s.calendar_provider)
    integration = await _get_integration(session, user_id, provider)
    cal = get_calendar_provider()
    events = await cal.list_events(integration, start, end)
    return [
        CalendarEventOut(
            id=e.id,
            title=e.title,
            description=e.description,
            start=e.start,
            end=e.end,
            location=e.location,
            attendee_emails=e.attendees,
            provider_event_id=e.id,
            provider=provider.value,
        )
        for e in events
    ]


async def create_calendar_event(
    session: AsyncSession, user_id: UUID, data: CalendarEventCreate
) -> CalendarEventOut:
    from app.core.config import settings as s
    from app.providers.calendar.base import CalendarEventCreate as ProviderCreate
    provider = CalendarProviderEnum(s.calendar_provider)
    integration = await _get_integration(session, user_id, provider)
    cal = get_calendar_provider()
    event = await cal.create_event(
        integration,
        ProviderCreate(
            title=data.title,
            description=data.description,
            start=data.start,
            end=data.end,
            location=data.location,
            attendees=data.attendee_emails,
        ),
    )
    return CalendarEventOut(
        id=event.id,
        title=event.title,
        description=event.description,
        start=event.start,
        end=event.end,
        location=event.location,
        attendee_emails=event.attendees,
        provider_event_id=event.id,
        provider=provider.value,
    )


async def get_availability(
    session: AsyncSession, user_id: UUID, start: datetime, end: datetime
) -> list[TimeSlotOut]:
    from app.core.config import settings as s
    provider = CalendarProviderEnum(s.calendar_provider)
    integration = await _get_integration(session, user_id, provider)
    cal = get_calendar_provider()
    slots = await cal.get_availability(integration, start, end)
    return [TimeSlotOut(start=slot.start, end=slot.end, available=slot.is_free) for slot in slots]


async def list_integrations(
    session: AsyncSession, user_id: UUID
) -> list[CalendarIntegrationOut]:
    """Return all calendar integrations for the given user."""
    rows = (
        await session.execute(
            select(UserCalendarIntegration).where(
                UserCalendarIntegration.user_id == user_id
            )
        )
    ).scalars().all()
    return [CalendarIntegrationOut.model_validate(row) for row in rows]
