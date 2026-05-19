"""Stub messaging provider — logs only, no external calls (test / CI)."""
from __future__ import annotations

import uuid as _uuid
from uuid import UUID

import structlog

from app.providers.messaging.base import InboundMessage, MessageResult

logger: structlog.BoundLogger = structlog.get_logger(__name__)


class StubMessagingProvider:
    """No-op provider that logs and returns fake IDs. Safe for tests and CI."""

    def __init__(self) -> None:
        self._sms_log: list[dict] = []
        self._email_log: list[dict] = []

    def clear(self) -> None:
        """Reset all captured messages (call between tests)."""
        self._sms_log.clear()
        self._email_log.clear()

    async def send_sms(
        self,
        to: str,
        body: str,
        *,
        team_id: UUID | None = None,
        idempotency_key: str | None = None,
    ) -> MessageResult:
        key = idempotency_key or str(_uuid.uuid4())
        logger.info("stub.sms", to=to, body=body[:50], idempotency_key=key)
        self._sms_log.append({"to": to, "body": body, "idempotency_key": key})
        return MessageResult(
            provider_message_id=f"stub-sms-{key}",
            provider="stub",
            to=to,
        )

    async def send_email(
        self,
        to: str,
        subject: str,
        body_html: str,
        body_text: str = "",
        *,
        team_id: UUID | None = None,
        idempotency_key: str | None = None,
        from_address: str | None = None,
        unsubscribe_url: str | None = None,
    ) -> MessageResult:
        key = idempotency_key or str(_uuid.uuid4())
        logger.info("stub.email", to=to, subject=subject, idempotency_key=key)
        self._email_log.append({"to": to, "subject": subject, "idempotency_key": key})
        return MessageResult(
            provider_message_id=f"stub-email-{key}",
            provider="stub",
            to=to,
        )

    async def handle_inbound_webhook(self, payload: dict, signature: str) -> InboundMessage:
        return InboundMessage(
            from_=payload.get("from", "stub@example.com"),
            to=payload.get("to", ""),
            body=payload.get("body", ""),
            provider="stub",
            raw_payload=payload,
        )

    async def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        return True
