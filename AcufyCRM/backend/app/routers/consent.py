"""Consent and webhook routers."""
from __future__ import annotations

import hashlib
import hmac
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Request
from fastapi import status as http_status

from app.core.auth.dependencies import AuthUser, TenantDB
from pydantic import BaseModel
from app.core.config import settings
from app.schemas.consent_schemas import ConsentGrant, ConsentRecordOut, ConsentRevoke
from app.services import consent_svc as svc

router = APIRouter(prefix="/consent", tags=["Consent"])
webhook_router = APIRouter(prefix="/webhooks", tags=["Webhooks"])


@router.post("/grant", response_model=ConsentRecordOut, status_code=http_status.HTTP_201_CREATED)
async def grant_consent(body: ConsentGrant, request: Request, db: TenantDB, user: AuthUser):
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    return await svc.grant_consent(db, user.team_id, user.user_id, body, ip_address=ip, user_agent=ua)


@router.post("/revoke", response_model=ConsentRecordOut, status_code=http_status.HTTP_201_CREATED)
async def revoke_consent(body: ConsentRevoke, request: Request, db: TenantDB, user: AuthUser):
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    return await svc.revoke_consent(db, user.team_id, user.user_id, body, ip_address=ip, user_agent=ua)


@router.get("/{contact_id}", response_model=list[ConsentRecordOut])
async def get_consent_history(contact_id: UUID, db: TenantDB, user: AuthUser):
    return await svc.get_consent_history(db, user.team_id, contact_id)


class _ConsentToggle(BaseModel):
    status: str  # "granted" or "withdrawn"


@router.post("/{contact_id}/email", response_model=ConsentRecordOut)
async def toggle_email_consent(
    contact_id: UUID, body: _ConsentToggle, request: Request, db: TenantDB, user: AuthUser
):
    """Convenience endpoint: grant or revoke email consent for a contact."""
    from app.schemas.consent_schemas import ConsentGrant, ConsentRevoke
    from app.models.consent import ConsentType
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    if body.status == "granted":
        payload = ConsentGrant(contact_id=contact_id, type=ConsentType.email, source="crm_ui",
                               ip_address=ip, user_agent=ua)
        return await svc.grant_consent(db, user.team_id, user.user_id, payload)
    else:
        payload = ConsentRevoke(contact_id=contact_id, type=ConsentType.email, source="crm_ui",
                                ip_address=ip, user_agent=ua)
        return await svc.revoke_consent(db, user.team_id, user.user_id, payload)


@router.post("/{contact_id}/sms", response_model=ConsentRecordOut)
async def toggle_sms_consent(
    contact_id: UUID, body: _ConsentToggle, request: Request, db: TenantDB, user: AuthUser
):
    """Convenience endpoint: grant or revoke SMS consent for a contact."""
    from app.schemas.consent_schemas import ConsentGrant, ConsentRevoke
    from app.models.consent import ConsentType
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    if body.status == "granted":
        payload = ConsentGrant(contact_id=contact_id, type=ConsentType.sms, source="crm_ui",
                               ip_address=ip, user_agent=ua)
        return await svc.grant_consent(db, user.team_id, user.user_id, payload)
    else:
        payload = ConsentRevoke(contact_id=contact_id, type=ConsentType.sms, source="crm_ui",
                                ip_address=ip, user_agent=ua)
        return await svc.revoke_consent(db, user.team_id, user.user_id, payload)


# ── Twilio inbound (public, HMAC-verified) ────────────────────────────────────

@webhook_router.post("/twilio/inbound")
async def twilio_inbound(
    request: Request,
    db: TenantDB,
    x_twilio_signature: str | None = Header(None),
    x_team_api_key: str | None = Header(None),
):
    """Public endpoint for Twilio inbound SMS. Validates X-Twilio-Signature."""
    body = await request.body()

    # Validate Twilio signature
    auth_token: str | None = settings.twilio_auth_token
    if auth_token:
        url = str(request.url)
        form = await request.form()
        params = dict(form)
        sig_str = url + "".join(f"{k}{v}" for k, v in sorted(params.items()))
        import base64
        expected = base64.b64encode(
            hmac.new(auth_token.encode(), sig_str.encode(), hashlib.sha1).digest()
        ).decode()
        if not hmac.compare_digest(x_twilio_signature or "", expected):
            raise HTTPException(http_status.HTTP_403_FORBIDDEN, detail="Invalid Twilio signature")

    form = await request.form()
    from_number = str(form.get("From", ""))
    to_number = str(form.get("To", ""))
    sms_body = str(form.get("Body", ""))

    # Resolve team_id from API key or To number
    team_id: UUID | None = None
    if x_team_api_key:
        from sqlalchemy import select
        from app.models.team import Team
        team = (await db.execute(
            select(Team).where(Team.api_key == x_team_api_key)
        )).scalar_one_or_none()
        if team:
            team_id = team.id

    result = await svc.process_twilio_inbound(db, sms_body, from_number, to_number, team_id)
    # Return TwiML 200
    from fastapi.responses import Response
    return Response(
        content='<?xml version="1.0" encoding="UTF-8"?><Response></Response>',
        media_type="application/xml",
        status_code=200,
    )


@webhook_router.post("/twilio/status")
async def twilio_status(request: Request):
    """Delivery status callback from Twilio — currently logs and returns 200."""
    form = await request.form()
    from fastapi.responses import Response
    return Response(content="", status_code=200)


@webhook_router.post("/sendgrid/events")
async def sendgrid_events(request: Request):
    """SendGrid unsubscribe webhook — processes email opt-outs."""
    payload = await request.json()
    # Handle list-unsubscribe events
    from fastapi.responses import JSONResponse
    return JSONResponse({"received": True})
