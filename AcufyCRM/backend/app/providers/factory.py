"""Provider factory — resolves concrete provider instances from settings."""
from __future__ import annotations

from functools import lru_cache

from app.core.config import settings


@lru_cache(maxsize=1)
def get_email_provider():
    """Return the configured email MessagingProvider."""
    match settings.email_provider:
        case "sendgrid":
            from app.providers.messaging.sendgrid_email import SendGridEmailProvider
            return SendGridEmailProvider()
        case "stub" | _:
            from app.providers.messaging.stub import StubMessagingProvider
            return StubMessagingProvider()


@lru_cache(maxsize=1)
def get_sms_provider():
    """Return the configured SMS MessagingProvider."""
    match settings.sms_provider:
        case "twilio":
            from app.providers.messaging.twilio_sms import TwilioSmsProvider
            return TwilioSmsProvider()
        case "stub" | _:
            from app.providers.messaging.stub import StubMessagingProvider
            return StubMessagingProvider()


@lru_cache(maxsize=1)
def get_storage_provider():
    """Return the configured StorageProvider."""
    match settings.storage_provider:
        case "s3":
            from app.providers.storage.s3 import S3StorageProvider
            return S3StorageProvider()
        case "minio" | _:
            from app.providers.storage.minio import MinioStorageProvider
            return MinioStorageProvider()


@lru_cache(maxsize=1)
def get_calendar_provider():
    """Return the configured CalendarProvider."""
    match settings.calendar_provider:
        case "microsoft":
            from app.providers.calendar.microsoft import MicrosoftCalendarProvider
            return MicrosoftCalendarProvider()
        case "google" | _:
            from app.providers.calendar.google import GoogleCalendarProvider
            return GoogleCalendarProvider()
