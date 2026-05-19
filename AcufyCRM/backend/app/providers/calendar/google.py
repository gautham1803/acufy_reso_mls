"""Google Calendar provider (OAuth2)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import httpx
import structlog

from app.core.config import settings
from app.models.user import UserCalendarIntegration
from app.providers.calendar.base import (
    CalendarEvent,
    CalendarEventCreate,
    TimeSlot,
)

logger: structlog.BoundLogger = structlog.get_logger(__name__)

_SCOPES = [
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/calendar.readonly",
]
_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
_TOKEN_URL = "https://oauth2.googleapis.com/token"
_CALENDAR_API = "https://www.googleapis.com/calendar/v3"


def _decrypt(encrypted: str) -> str:
    """Decrypt a Fernet-encrypted token."""
    from cryptography.fernet import Fernet

    key = settings.token_encryption_key
    if not key:
        return encrypted  # dev passthrough
    f = Fernet(key.encode() if isinstance(key, str) else key)
    return f.decrypt(encrypted.encode()).decode()


def _parse_dt(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


class GoogleCalendarProvider:
    """Interact with Google Calendar API on behalf of a user."""

    async def get_auth_url(self, state: str) -> str:
        import urllib.parse

        params = {
            "client_id": settings.google_client_id,
            "redirect_uri": settings.google_redirect_uri,
            "response_type": "code",
            "scope": " ".join(_SCOPES),
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
        }
        return f"{_AUTH_URL}?{urllib.parse.urlencode(params)}"

    async def exchange_code(self, code: str) -> dict[str, str]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                _TOKEN_URL,
                data={
                    "code": code,
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "redirect_uri": settings.google_redirect_uri,
                    "grant_type": "authorization_code",
                },
            )
            resp.raise_for_status()
            return resp.json()

    async def refresh_token(self, refresh_token: str) -> dict[str, str]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                _TOKEN_URL,
                data={
                    "refresh_token": refresh_token,
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "grant_type": "refresh_token",
                },
            )
            resp.raise_for_status()
            return resp.json()

    async def _access_token(self, integration: UserCalendarIntegration) -> str:
        return _decrypt(integration.access_token_encrypted)

    async def list_events(
        self,
        user_integration: UserCalendarIntegration,
        start: datetime,
        end: datetime,
    ) -> list[CalendarEvent]:
        token = await self._access_token(user_integration)
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{_CALENDAR_API}/calendars/primary/events",
                headers={"Authorization": f"Bearer {token}"},
                params={
                    "timeMin": start.astimezone(timezone.utc).isoformat(),
                    "timeMax": end.astimezone(timezone.utc).isoformat(),
                    "singleEvents": "true",
                    "orderBy": "startTime",
                    "maxResults": 250,
                },
            )
            resp.raise_for_status()
            items = resp.json().get("items", [])

        events = []
        for item in items:
            s = item.get("start", {})
            e = item.get("end", {})
            events.append(
                CalendarEvent(
                    id=item["id"],
                    title=item.get("summary", ""),
                    start=_parse_dt(s.get("dateTime", s.get("date", ""))),
                    end=_parse_dt(e.get("dateTime", e.get("date", ""))),
                    description=item.get("description", ""),
                    location=item.get("location", ""),
                    attendees=[a["email"] for a in item.get("attendees", [])],
                    html_link=item.get("htmlLink", ""),
                    provider="google",
                )
            )
        return events

    async def create_event(
        self,
        user_integration: UserCalendarIntegration,
        event: CalendarEventCreate,
    ) -> CalendarEvent:
        token = await self._access_token(user_integration)
        body: dict[str, Any] = {
            "summary": event.title,
            "description": event.description,
            "location": event.location,
            "start": {"dateTime": event.start.isoformat(), "timeZone": "UTC"},
            "end": {"dateTime": event.end.isoformat(), "timeZone": "UTC"},
            "attendees": [{"email": a} for a in event.attendees],
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                f"{_CALENDAR_API}/calendars/primary/events",
                headers={"Authorization": f"Bearer {token}"},
                json=body,
            )
            resp.raise_for_status()
            item = resp.json()

        s = item["start"]
        e = item["end"]
        return CalendarEvent(
            id=item["id"],
            title=item.get("summary", ""),
            start=_parse_dt(s.get("dateTime", s.get("date", ""))),
            end=_parse_dt(e.get("dateTime", e.get("date", ""))),
            description=item.get("description", ""),
            location=item.get("location", ""),
            attendees=[a["email"] for a in item.get("attendees", [])],
            html_link=item.get("htmlLink", ""),
            provider="google",
        )

    async def get_availability(
        self,
        user_integration: UserCalendarIntegration,
        start: datetime,
        end: datetime,
    ) -> list[TimeSlot]:
        """Return list of busy slots from Google FreeBusy API."""
        token = await self._access_token(user_integration)
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                f"{_CALENDAR_API}/freeBusy",
                headers={"Authorization": f"Bearer {token}"},
                json={
                    "timeMin": start.astimezone(timezone.utc).isoformat(),
                    "timeMax": end.astimezone(timezone.utc).isoformat(),
                    "items": [{"id": "primary"}],
                },
            )
            resp.raise_for_status()
            busy = resp.json().get("calendars", {}).get("primary", {}).get("busy", [])

        return [
            TimeSlot(
                start=_parse_dt(slot["start"]),
                end=_parse_dt(slot["end"]),
                is_free=False,
            )
            for slot in busy
        ]
