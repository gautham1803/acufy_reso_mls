"""Twilio SMS provider."""
from __future__ import annotations

import hashlib
import hmac
import urllib.parse
from uuid import UUID

import structlog
from twilio.rest import Client as TwilioClient

from app.core.config import settings
from app.providers.messaging.base import InboundMessage, MessageResult

logger: structlog.BoundLogger = structlog.get_logger(__name__)


class TwilioSmsProvider:
    """Send and receive SMS via Twilio."""

    def __init__(self) -> None:
        self._client = TwilioClient(settings.twilio_account_sid, settings.twilio_auth_token)

    async def send_sms(
        self,
        to: str,
        body: str,
        *,
        team_id: UUID,
        idempotency_key: str,
    ) -> MessageResult:
        import asyncio

        loop = asyncio.get_event_loop()
        kwargs: dict = {"body": body, "from_": settings.twilio_from_number, "to": to}
        if settings.twilio_messaging_service_sid:
            kwargs["messaging_service_sid"] = settings.twilio_messaging_service_sid
        msg = await loop.run_in_executor(
            None,
            lambda: self._client.messages.create(**kwargs),
        )
        logger.info("twilio.sms_sent", to=to, sid=msg.sid, team_id=str(team_id))
        return MessageResult(provider_message_id=msg.sid, provider="twilio", to=to)

    async def send_email(self, *args, **kwargs) -> MessageResult:  # type: ignore[override]
        raise NotImplementedError("Twilio does not support email")

    async def handle_inbound_webhook(self, payload: dict, signature: str) -> InboundMessage:
        return InboundMessage(
            from_=payload.get("From", ""),
            to=payload.get("To", ""),
            body=payload.get("Body", ""),
            provider="twilio",
            raw_payload=payload,
        )

    async def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        """Validate Twilio webhook using X-Twilio-Signature."""
        from twilio.request_validator import RequestValidator

        validator = RequestValidator(settings.twilio_auth_token)
        # payload is expected to be URL-encoded form bytes
        params = dict(urllib.parse.parse_qsl(payload.decode()))
        url = settings.twilio_webhook_url
        return validator.validate(url, params, signature)
