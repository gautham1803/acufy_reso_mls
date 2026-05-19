"""Fire-and-forget helper that pushes lead events to AcufyCRM's ingest endpoint."""
from __future__ import annotations

import asyncio
import logging
from typing import Any

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

_INGEST_URL = f"{settings.crm_base_url}/api/v1/leads/ingest"
_HEADERS = {
    "X-CRM-API-Key": settings.crm_ingest_api_key,
    "Content-Type": "application/json",
}


async def emit_lead_event(payload: dict[str, Any]) -> None:
    """Send a lead event to the CRM asynchronously. Silently drops on failure."""
    if not settings.crm_ingest_api_key:
        return

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.post(_INGEST_URL, json=payload, headers=_HEADERS)
            if resp.status_code not in (200, 201):
                logger.warning("crm_emit.failed status=%s body=%s", resp.status_code, resp.text[:200])
    except Exception as exc:
        logger.warning("crm_emit.error: %s", exc)


def fire_lead_event(payload: dict[str, Any]) -> None:
    """Schedule emit_lead_event as a background task without blocking the caller."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(emit_lead_event(payload))
    except Exception:
        pass
