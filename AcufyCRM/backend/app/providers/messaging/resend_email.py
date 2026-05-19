"""SendGrid email provider."""
from __future__ import annotations

import structlog
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Content, From, Mail, To

from app.core.config import settings

logger: structlog.BoundLogger = structlog.get_logger(__name__)


class SendGridEmailProvider:
    """Send transactional email via SendGrid API."""

    def __init__(self) -> None:
        self._client = SendGridAPIClient(api_key=settings.sendgrid_api_key)

    async def send_sms(self, to: str, body: str) -> str:
        """Not supported by SendGrid email provider."""
        raise NotImplementedError("SendGridEmailProvider does not support SMS")

    async def send_email(
        self,
        to: str,
        subject: str,
        html_body: str,
        text_body: str = "",
        from_address: str | None = None,
    ) -> str:
        """Send an email via SendGrid and return the message ID."""
        from_addr = from_address or f"{settings.email_from_name} <{settings.email_from_address}>"

        message = Mail(
            from_email=From(from_addr),
            to_emails=To(to),
            subject=subject,
        )
        message.add_content(Content("text/html", html_body))
        if text_body:
            message.add_content(Content("text/plain", text_body))

        response = self._client.send(message)
        # SendGrid returns 202 Accepted; message ID is in the X-Message-Id header
        msg_id: str = response.headers.get("X-Message-Id", "")  # type: ignore[union-attr]
        logger.info("email.sent", to=to, subject=subject, msg_id=msg_id)
        return msg_id
