"""Activity tracking middleware for recording user interactions."""
import asyncio
import logging
import re
import uuid
from typing import Optional

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.database import AppSessionLocal
from app.models.user_activity import UserActivity

logger = logging.getLogger(__name__)

# Patterns for endpoints worth tracking
_LISTING_VIEW_RE = re.compile(r"^/api/v1/listings/(\d+)$")
SESSION_COOKIE = "session_id"


def _extract_listing_id(path: str) -> Optional[int]:
    m = _LISTING_VIEW_RE.match(path)
    return int(m.group(1)) if m else None


def _classify_event(method: str, path: str) -> Optional[str]:
    if method != "GET":
        return None
    if _LISTING_VIEW_RE.match(path):
        return "listing_view"
    if re.match(r"^/api/v1/listings$", path):
        return "listing_search"
    if re.match(r"^/api/v1/search/autocomplete", path):
        return "autocomplete"
    if re.match(r"^/api/v1/search/suggestions", path):
        return "suggestions"
    return None


async def _record_activity(
    event_type: str,
    session_id: str,
    user_id: Optional[int],
    listing_id: Optional[int],
    metadata: Optional[dict],
):
    try:
        async with AppSessionLocal() as db:
            db.add(
                UserActivity(
                    event_type=event_type,
                    session_id=session_id,
                    user_id=user_id,
                    listing_id=listing_id,
                    event_metadata=metadata or {},
                )
            )
            await db.commit()
    except Exception as e:
        logger.debug(f"Activity tracking error: {e}")


class ActivityTrackingMiddleware(BaseHTTPMiddleware):
    """Records listing views and search events for recommendation engine."""

    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)

    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)

        event_type = _classify_event(request.method, request.url.path)
        if event_type and response.status_code == 200:
            session_id = request.cookies.get(SESSION_COOKIE) or str(uuid.uuid4())
            user_id: Optional[int] = getattr(request.state, "user_id", None)
            listing_id = _extract_listing_id(request.url.path)

            metadata = {}
            if event_type in ("listing_search", "autocomplete", "suggestions"):
                metadata["query"] = dict(request.query_params)

            asyncio.create_task(
                _record_activity(event_type, session_id, user_id, listing_id, metadata)
            )

        return response
