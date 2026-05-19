"""Messaging provider — Protocol + shared result types."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable
from uuid import UUID


@dataclass
class MessageResult:
    provider_message_id: str
    provider: str
    to: str


@dataclass
class InboundMessage:
    from_: str
    to: str
    body: str
    provider: str
    raw_payload: dict = field(default_factory=dict)


@runtime_checkable
class MessagingProvider(Protocol):
    """Abstract interface for all messaging providers (SMS + Email)."""

    async def send_sms(
        self,
        to: str,
        body: str,
        *,
        team_id: UUID,
        idempotency_key: str,
    ) -> MessageResult: ...

    async def send_email(
        self,
        to: str,
        subject: str,
        body_html: str,
        body_text: str = "",
        *,
        team_id: UUID,
        idempotency_key: str,
        from_address: str | None = None,
        unsubscribe_url: str | None = None,
    ) -> MessageResult: ...

    async def handle_inbound_webhook(
        self, payload: dict, signature: str
    ) -> InboundMessage: ...

    async def verify_webhook_signature(
        self, payload: bytes, signature: str
    ) -> bool: ...
