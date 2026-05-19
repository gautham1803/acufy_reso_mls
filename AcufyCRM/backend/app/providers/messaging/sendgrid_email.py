"""SendGrid email provider."""
from __future__ import annotations

import hashlib
import hmac
from uuid import UUID

import structlog
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, From, To, Content, Header

from app.core.config import settings
from app.providers.messaging.base import InboundMessage, MessageResult

logger: structlog.BoundLogger = structlog.get_logger(__name__)


class SendGridEmailProvider:
    """Send transactional email via SendGrid v3 API."""

    def __init__(self) -> None:
        self._client = SendGridAPIClient(settings.sendgrid_api_key)

    async def send_sms(self, to: str, body: str, *, team_id: UUID, idempotency_key: str) -> MessageResult:
        raise NotImplementedError("SendGrid does not support SMS")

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
    ) -> MessageResult:
        from_addr = from_address or settings.email_from_address or settings.sendgrid_from_email
        message = Mail(
            from_email=from_addr,
            to_emails=to,
            subject=subject,
        )
        if body_text:
            message.add_content(Content("text/plain", body_text))
        message.add_content(Content("text/html", body_html or f"<p>{body_text}</p>"))
        if unsubscribe_url:
            message.add_header(Header("List-Unsubscribe", f"<{unsubscribe_url}>"))

        import asyncio
        loop = asyncio.get_event_loop()
        try:
            response = await loop.run_in_executor(
                None, lambda: self._client.send(message)
            )
        except Exception as exc:
            body = ""
            try:
                body = exc.read().decode("utf-8", errors="replace")  # type: ignore[attr-defined]
            except Exception:
                pass
            logger.error(
                "sendgrid.send_error",
                to=to,
                from_addr=from_addr,
                subject=subject,
                status=getattr(exc, "code", None) or getattr(exc, "status", None),
                body=body,
                exc=str(exc),
            )
            raise
        msg_id = response.headers.get("X-Message-Id", idempotency_key)
        logger.info("sendgrid.email_sent", to=to, msg_id=msg_id, team_id=str(team_id))
        return MessageResult(provider_message_id=msg_id, provider="sendgrid", to=to)

    async def handle_inbound_webhook(self, payload: dict, signature: str) -> InboundMessage:
        return InboundMessage(
            from_=payload.get("from", ""),
            to=payload.get("to", ""),
            body=payload.get("text", payload.get("html", "")),
            provider="sendgrid",
            raw_payload=payload,
        )

    async def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        secret = settings.sendgrid_webhook_secret
        if not secret:
            return True
        expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)
