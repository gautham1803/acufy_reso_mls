"""Calendar provider — Protocol + shared data types."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol, runtime_checkable

from app.models.user import UserCalendarIntegration


@dataclass
class CalendarEvent:
    id: str
    title: str
    start: datetime
    end: datetime
    description: str = ""
    location: str = ""
    attendees: list[str] = field(default_factory=list)
    html_link: str = ""
    provider: str = ""


@dataclass
class CalendarEventCreate:
    title: str
    start: datetime
    end: datetime
    description: str = ""
    location: str = ""
    attendees: list[str] = field(default_factory=list)


@dataclass
class TimeSlot:
    start: datetime
    end: datetime
    is_free: bool = True


@runtime_checkable
class CalendarProvider(Protocol):
    """Abstract interface for calendar integrations."""

    async def list_events(
        self,
        user_integration: UserCalendarIntegration,
        start: datetime,
        end: datetime,
    ) -> list[CalendarEvent]: ...

    async def create_event(
        self,
        user_integration: UserCalendarIntegration,
        event: CalendarEventCreate,
    ) -> CalendarEvent: ...

    async def get_availability(
        self,
        user_integration: UserCalendarIntegration,
        start: datetime,
        end: datetime,
    ) -> list[TimeSlot]: ...

    async def get_auth_url(self, state: str) -> str: ...

    async def exchange_code(
        self, code: str
    ) -> dict[str, str]: ...

    async def refresh_token(
        self, refresh_token: str
    ) -> dict[str, str]: ...
