"""Calendar router."""
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi import status as http_status
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth.dependencies import AuthUser, TenantDB
from app.core.db import get_db
from app.schemas.calendar_schemas import (
    CalendarAuthUrl,
    CalendarEventCreate,
    CalendarEventOut,
    CalendarIntegrationOut,
    TimeSlotOut,
)
from app.services import calendar_svc as svc

router = APIRouter(prefix="/calendar", tags=["Calendar"])


@router.get("/auth/{provider}", response_model=CalendarAuthUrl)
async def get_auth_url(provider: str, user: AuthUser):
    return await svc.get_auth_url(provider, user.user_id)


@router.get("/auth/{provider}/callback", response_model=CalendarIntegrationOut)
async def handle_callback(
    provider: str,
    code: str = Query(...),
    db: TenantDB = ...,
    user: AuthUser = ...,
):
    return await svc.handle_callback(db, provider, user.user_id, code)


@router.get("/google/callback", include_in_schema=False)
async def google_oauth_callback(
    code: str = Query(None),
    state: str = Query(""),
    error: str = Query(None),
    session: AsyncSession = Depends(get_db),
):
    """Public OAuth2 callback — Google redirects here after user grants access.
    This route is called directly by Google (no JWT auth header).
    The user_id is encoded in the OAuth `state` parameter.
    """
    def _popup_html(msg: str, body: str = "") -> HTMLResponse:
        script = (
            "<script>"
            f"if(window.opener){{window.opener.postMessage('{msg}','*');window.close();}}"
            f"else{{document.write('{body}');}}"
            "</script>"
        )
        return HTMLResponse(f"<html><body>{script}</body></html>")

    if error:
        return _popup_html("google_calendar_error", f"Authorization failed: {error}")

    if not code:
        return HTMLResponse("<html><body><p>Missing code parameter.</p></body></html>", status_code=400)

    # state format: "{user_id}:{random_token}"
    try:
        user_id = UUID(state.split(":")[0])
    except Exception:
        return _popup_html("google_calendar_error", "Invalid state parameter.")

    try:
        await svc.handle_callback(session, "google", user_id, code)
        return _popup_html(
            "google_calendar_connected",
            "Google Calendar connected! You may close this window.",
        )
    except Exception as exc:
        return _popup_html("google_calendar_error", str(exc))


@router.get("/integrations", response_model=list[CalendarIntegrationOut])
async def list_user_integrations(user: AuthUser, db: TenantDB):
    """List all calendar integrations for the current user."""
    return await svc.list_integrations(db, user.user_id)


@router.delete("/integrations/{provider}", status_code=http_status.HTTP_204_NO_CONTENT)
async def disconnect(provider: str, db: TenantDB, user: AuthUser):
    await svc.disconnect_calendar(db, user.user_id, provider)


@router.get("/events", response_model=list[CalendarEventOut])
async def list_events(
    db: TenantDB,
    user: AuthUser,
    start: datetime = Query(...),
    end: datetime = Query(...),
):
    try:
        return await svc.list_calendar_events(db, user.user_id, start, end)
    except Exception:
        # Calendar token may be expired or not connected — return empty list gracefully
        return []


@router.post("/events", response_model=CalendarEventOut, status_code=http_status.HTTP_201_CREATED)
async def create_event(body: CalendarEventCreate, db: TenantDB, user: AuthUser):
    return await svc.create_calendar_event(db, user.user_id, body)


@router.get("/availability", response_model=list[TimeSlotOut])
async def get_availability(
    db: TenantDB,
    user: AuthUser,
    start: datetime = Query(...),
    end: datetime = Query(...),
):
    return await svc.get_availability(db, user.user_id, start, end)
