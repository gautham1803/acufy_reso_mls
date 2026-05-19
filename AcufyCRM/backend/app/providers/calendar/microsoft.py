"""Microsoft Graph Calendar provider (OAuth2 — MSAL)."""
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

_GRAPH_API = "https://graph.microsoft.com/v1.0"
_AUTH_BASE = "https://login.microsoftonline.com"
_SCOPES = ["Calendars.ReadWrite", "offline_access"]


def _decrypt(encrypted: str) -> str:
    from cryptography.fernet import Fernet

    key = settings.token_encryption_key
    if not key:
        return encrypted
    f = Fernet(key.encode() if isinstance(key, str) else key)
    return f.decrypt(encrypted.encode()).decode()


def _parse_dt(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


class MicrosoftCalendarProvider:
    """Interact with Microsoft Graph Calendar API on behalf of a user."""

    def __init__(self) -> None:
        self._tenant_id = settings.microsoft_tenant_id
        self._client_id = settings.microsoft_client_id
        self._client_secret = settings.microsoft_client_secret
        self._redirect_uri = settings.microsoft_redirect_uri

    async def get_auth_url(self, state: str) -> str:
        import urllib.parse

        params = {
            "client_id": self._client_id,
            "redirect_uri": self._redirect_uri,
            "response_type": "code",
            "scope": " ".join(_SCOPES),
            "state": state,
        }
        url = f"{_AUTH_BASE}/{self._tenant_id}/oauth2/v2.0/authorize"
        return f"{url}?{urllib.parse.urlencode(params)}"

    async def exchange_code(self, code: str) -> dict[str, str]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                f"{_AUTH_BASE}/{self._tenant_id}/oauth2/v2.0/token",
                data={
                    "code": code,
                    "client_id": self._client_id,
                    "client_secret": self._client_secret,
                    "redirect_uri": self._redirect_uri,
                    "grant_type": "authorization_code",
                },
            )
            resp.raise_for_status()
            return resp.json()

    async def refresh_token(self, refresh_token: str) -> dict[str, str]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                f"{_AUTH_BASE}/{self._tenant_id}/oauth2/v2.0/token",
                data={
                    "refresh_token": refresh_token,
                    "client_id": self._client_id,
                    "client_secret": self._client_secret,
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
        start_str = start.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        end_str = end.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{_GRAPH_API}/me/calendarView",
                headers={"Authorization": f"Bearer {token}"},
                params={"startDateTime": start_str, "endDateTime": end_str, "$top": 250},
            )
            resp.raise_for_status()
            items = resp.json().get("value", [])

        events = []
        for item in items:
            events.append(
                CalendarEvent(
                    id=item["id"],
                    title=item.get("subject", ""),
                    start=_parse_dt(item["start"]["dateTime"]),
                    end=_parse_dt(item["end"]["dateTime"]),
                    description=item.get("bodyPreview", ""),
                    location=item.get("location", {}).get("displayName", ""),
                    attendees=[a["emailAddress"]["address"] for a in item.get("attendees", [])],
                    html_link=item.get("webLink", ""),
                    provider="microsoft",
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
            "subject": event.title,
            "body": {"contentType": "text", "content": event.description},
            "location": {"displayName": event.location},
            "start": {
                "dateTime": event.start.strftime("%Y-%m-%dT%H:%M:%S"),
                "timeZone": "UTC",
            },
            "end": {
                "dateTime": event.end.strftime("%Y-%m-%dT%H:%M:%S"),
                "timeZone": "UTC",
            },
            "attendees": [
                {"emailAddress": {"address": a}, "type": "required"}
                for a in event.attendees
            ],
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                f"{_GRAPH_API}/me/events",
                headers={"Authorization": f"Bearer {token}"},
                json=body,
            )
            resp.raise_for_status()
            item = resp.json()

        return CalendarEvent(
            id=item["id"],
            title=item.get("subject", ""),
            start=_parse_dt(item["start"]["dateTime"]),
            end=_parse_dt(item["end"]["dateTime"]),
            description=item.get("bodyPreview", ""),
            location=item.get("location", {}).get("displayName", ""),
            attendees=[a["emailAddress"]["address"] for a in item.get("attendees", [])],
            html_link=item.get("webLink", ""),
            provider="microsoft",
        )

    async def get_availability(
        self,
        user_integration: UserCalendarIntegration,
        start: datetime,
        end: datetime,
    ) -> list[TimeSlot]:
        token = await self._access_token(user_integration)
        start_str = start.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        end_str = end.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                f"{_GRAPH_API}/me/calendar/getSchedule",
                headers={"Authorization": f"Bearer {token}"},
                json={
                    "schedules": ["me"],
                    "startTime": {"dateTime": start_str, "timeZone": "UTC"},
                    "endTime": {"dateTime": end_str, "timeZone": "UTC"},
                    "availabilityViewInterval": 30,
                },
            )
            resp.raise_for_status()
            schedule = resp.json().get("value", [{}])[0]
            busy = schedule.get("scheduleItems", [])

        return [
            TimeSlot(
                start=_parse_dt(slot["start"]["dateTime"]),
                end=_parse_dt(slot["end"]["dateTime"]),
                is_free=False,
            )
            for slot in busy
            if slot.get("status") == "busy"
        ]
