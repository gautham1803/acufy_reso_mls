"""Contacts router."""
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from fastapi import status as http_status
from pydantic import BaseModel, Field
from typing import Literal, Optional

from app.core.auth.dependencies import AuthUser, ManagerUser, TenantDB
from app.models.contact import ContactStage
from app.schemas.activities import ActivityOut
from app.schemas.common import Page
from app.schemas.contacts import ContactConvertRequest, ContactCreate, ContactOut, ContactUpdate
from app.schemas.deals import DealOut
from app.services import contacts as svc

router = APIRouter(prefix="/contacts", tags=["Contacts"])


@router.get("", response_model=Page[ContactOut])
async def list_contacts(
    db: TenantDB,
    user: AuthUser,
    stage: ContactStage | None = Query(None),
    cursor: str | None = Query(None),
    limit: int = Query(50),
    sort_by: str = Query("created_at"),
    sort_dir: str = Query("desc"),
    account_id: UUID | None = Query(None),
    owner_user_id: UUID | None = Query(None),
    consent_sms: bool | None = Query(None),
    consent_email: bool | None = Query(None),
    q: str | None = Query(None),
):
    result = await svc.list_contacts(
        db, user.team_id,
        cursor=cursor, limit=limit, sort_by=sort_by, sort_dir=sort_dir,
        stage=stage,
        account_id=account_id, owner_user_id=owner_user_id,
        consent_sms=consent_sms, consent_email=consent_email, q=q,
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.post("", response_model=ContactOut, status_code=http_status.HTTP_201_CREATED)
async def create_contact(body: ContactCreate, db: TenantDB, user: AuthUser):
    return await svc.create_contact(db, user.team_id, user.user_id, body)


@router.get("/hot-leads", response_model=list[ContactOut])
async def get_hot_leads(
    db: TenantDB,
    user: AuthUser,
    limit: int = Query(default=100, le=200),
):
    """Return all active leads and prospects sorted by most-recent activity."""
    from sqlalchemy import select, desc, func, null
    from app.models.contact import Contact, ContactStage as CS
    from app.models.activity import Activity

    # Subquery: most recent activity timestamp per contact
    last_act_sq = (
        select(func.max(Activity.occurred_at))
        .where(Activity.contact_id == Contact.id)
        .correlate(Contact)
        .scalar_subquery()
    )

    rows = (
        await db.execute(
            select(Contact, last_act_sq.label("last_activity_at"))
            .where(
                Contact.team_id == user.team_id,
                Contact.deleted_at.is_(None),
                Contact.stage.in_([CS.lead, CS.prospect]),
            )
            .order_by(desc(last_act_sq), desc(Contact.updated_at))
            .limit(limit)
        )
    ).all()

    # Attach last_activity_at to each Contact ORM object as a plain attribute
    contacts = []
    for row in rows:
        contact = row[0]
        contact.last_activity_at = row[1]  # datetime | None
        contacts.append(contact)
    return contacts


@router.get("/{contact_id}", response_model=ContactOut)
async def get_contact(contact_id: UUID, db: TenantDB, user: AuthUser):
    return await svc.get_contact(db, user.team_id, contact_id)


@router.put("/{contact_id}", response_model=ContactOut)
async def update_contact(contact_id: UUID, body: ContactUpdate, db: TenantDB, user: AuthUser):
    return await svc.update_contact(db, user.team_id, user.user_id, contact_id, body)


@router.delete("/{contact_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_contact(contact_id: UUID, db: TenantDB, user: ManagerUser):
    await svc.delete_contact(db, user.team_id, user.user_id, contact_id)


@router.get("/{contact_id}/activities", response_model=Page[ActivityOut])
async def contact_activities(
    contact_id: UUID,
    db: TenantDB,
    user: AuthUser,
    cursor: str | None = Query(None),
    limit: int = Query(50),
):
    result = await svc.get_contact_activities(
        db, user.team_id, contact_id, cursor=cursor, limit=limit,
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.post("/{contact_id}/find-matches", response_model=dict)
async def find_property_matches(
    contact_id: UUID,
    db: TenantDB,
    user: AuthUser,
    trigger_nurture: bool = Query(False, description="Also trigger Nurturer agent to draft email"),
):
    """Find MLS listings matching contact's budget and property preferences."""
    contact = await svc.get_contact(db, user.team_id, contact_id)

    budget_min = contact.budget_min
    budget_max = contact.budget_max
    prop_type = contact.property_type_preference or ""

    # Query MLS for matching listings
    matches = []
    try:
        from app.core.db import get_mls_db
        from sqlalchemy import text as sql_text

        conditions = ["l.standard_status IN ('Active', 'Coming Soon')"]
        params: dict = {}

        if budget_min:
            conditions.append("l.list_price >= :budget_min")
            params["budget_min"] = float(budget_min)
        if budget_max:
            conditions.append("l.list_price <= :budget_max")
            params["budget_max"] = float(budget_max)
        if prop_type:
            conditions.append("LOWER(l.property_type) LIKE :prop_type")
            params["prop_type"] = f"%{prop_type.lower()}%"

        where_clause = " AND ".join(conditions)
        mls_query = sql_text(f"""
            SELECT
                l.listing_key,
                CONCAT_WS(' ', l.street_number, l.street_name, l.street_suffix) AS address,
                l.city,
                l.state_or_province,
                l.postal_code,
                l.list_price,
                l.bedrooms_total,
                l.bathrooms_total_integer,
                l.living_area,
                l.property_type,
                l.public_remarks
            FROM property l
            WHERE {where_clause}
            ORDER BY l.list_price ASC
            LIMIT 5
        """)

        async for mls_session in get_mls_db():
            rows = (await mls_session.execute(mls_query, params)).mappings().all()
            matches = [dict(r) for r in rows]
            break
    except Exception as exc:
        import structlog as _log
        _log.get_logger(__name__).warning("property_match.mls_error", error=str(exc))

    result: dict = {
        "contact_id": str(contact_id),
        "contact_name": f"{contact.first_name} {contact.last_name}".strip(),
        "budget_min": float(budget_min) if budget_min else None,
        "budget_max": float(budget_max) if budget_max else None,
        "property_type": prop_type,
        "matches": matches,
        "match_count": len(matches),
    }

    # Optionally trigger Nurturer to draft property match email
    if trigger_nurture and matches and contact.email:
        try:
            from app.core.queue import enqueue_job
            property_lines = "\n".join(
                f"- {m.get('address','')}, {m.get('city','')} — ${m.get('list_price',0):,.0f} "
                f"({m.get('bedrooms_total','?')}bd/{m.get('bathrooms_total_integer','?')}ba)"
                for m in matches
            )
            await enqueue_job("qualify_new_lead", {
                "contact_id": str(contact_id),
                "team_id": str(user.team_id),
                "event_type": "property_match",
                "listing_address": f"{len(matches)} matched properties",
                "nurture_goal_override": (
                    f"Draft a personalized property-match email to {contact.first_name} {contact.last_name} "
                    f"<{contact.email}>. They are looking for: {prop_type or 'any property type'}, "
                    f"budget ${float(budget_min or 0):,.0f}–${float(budget_max or 0):,.0f}. "
                    f"Here are the top matching listings:\n{property_lines}\n\n"
                    "Write a warm, conversational email highlighting 2-3 of the best matches. "
                    "Include price, bedrooms, and a brief description. End with a call to schedule viewings."
                ),
            })
            result["nurture_queued"] = True
        except Exception as exc:
            result["nurture_queued"] = False
            result["nurture_error"] = str(exc)

    return result


@router.get("/{contact_id}/deals", response_model=Page[DealOut])
async def contact_deals(
    contact_id: UUID,
    db: TenantDB,
    user: AuthUser,
    cursor: str | None = Query(None),
    limit: int = Query(50),
):
    result = await svc.get_contact_deals(
        db, user.team_id, contact_id, cursor=cursor, limit=limit,
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.post("/{contact_id}/convert", response_model=ContactOut)
async def convert_contact(
    contact_id: UUID, body: ContactConvertRequest, db: TenantDB, user: AuthUser,
):
    return await svc.convert_contact(db, user.team_id, user.user_id, contact_id, body)


# ── Direct messaging ──────────────────────────────────────────────────────────

class SendMessageRequest(BaseModel):
    channel: Literal["email", "sms"]
    subject: Optional[str] = Field(None, description="Required for email channel")
    body: str
    body_text: Optional[str] = None


class SendMessageResult(BaseModel):
    contact_id: UUID
    channel: str
    provider_message_id: str
    provider: str


class CampaignSendRequest(BaseModel):
    channel: Literal["email", "sms"]
    subject: Optional[str] = Field(None, description="Required for email channel")
    body: str
    body_text: Optional[str] = None
    contact_ids: list[UUID] = Field(..., min_length=1, max_length=500)


class CampaignSendResponse(BaseModel):
    sent: list[UUID]
    skipped: list[UUID]
    failed: list[UUID]


@router.post(
    "/{contact_id}/message",
    response_model=SendMessageResult,
    status_code=http_status.HTTP_200_OK,
    summary="Send a direct message to a contact via SendGrid or Twilio",
)
async def send_contact_message(
    contact_id: UUID,
    body: SendMessageRequest,
    db: TenantDB,
    user: AuthUser,
):
    """Send a single email (SendGrid) or SMS (Twilio) to a contact.

    Respects the contact's consent flags: returns 422 if consent is absent.
    """
    from sqlalchemy import select
    from app.models.contact import Contact

    contact = (
        await db.execute(
            select(Contact).where(
                Contact.id == contact_id,
                Contact.team_id == user.team_id,
                Contact.deleted_at.is_(None),
            )
        )
    ).scalar_one_or_none()
    if contact is None:
        raise HTTPException(status_code=404, detail="Contact not found")

    if body.channel == "email":
        if not contact.consent_email:
            raise HTTPException(status_code=422, detail="Contact has not given email consent")
        if not contact.email:
            raise HTTPException(status_code=422, detail="Contact has no email address")
        if not body.subject:
            raise HTTPException(status_code=422, detail="subject is required for email channel")
        from app.providers.factory import get_email_provider
        import uuid as _uuid
        result = await get_email_provider().send_email(
            contact.email,
            body.subject,
            body.body,
            body_text=body.body_text or "",
            team_id=user.team_id,
            idempotency_key=str(_uuid.uuid4()),
        )
    else:
        if not contact.consent_sms:
            raise HTTPException(status_code=422, detail="Contact has not given SMS consent")
        if not contact.phone:
            raise HTTPException(status_code=422, detail="Contact has no phone number")
        from app.providers.factory import get_sms_provider
        import uuid as _uuid
        result = await get_sms_provider().send_sms(
            contact.phone,
            body.body,
            team_id=user.team_id,
            idempotency_key=str(_uuid.uuid4()),
        )

    return SendMessageResult(
        contact_id=contact_id,
        channel=body.channel,
        provider_message_id=result.provider_message_id,
        provider=result.provider,
    )


@router.post(
    "/campaign/send",
    response_model=CampaignSendResponse,
    status_code=http_status.HTTP_200_OK,
    summary="Send a campaign message to a list of contacts",
)
async def send_campaign(
    body: CampaignSendRequest,
    db: TenantDB,
    user: AuthUser,
):
    """Bulk-send email or SMS to up to 500 contacts.

    Contacts that lack consent or a destination address are silently skipped.
    Individual send failures are recorded in `failed` but do not abort the batch.
    """
    from sqlalchemy import select
    from app.models.contact import Contact
    from app.providers.factory import get_email_provider, get_sms_provider
    import uuid as _uuid

    contacts = (
        await db.execute(
            select(Contact).where(
                Contact.id.in_(body.contact_ids),
                Contact.team_id == user.team_id,
                Contact.deleted_at.is_(None),
            )
        )
    ).scalars().all()

    contact_map = {c.id: c for c in contacts}
    sent: list[UUID] = []
    skipped: list[UUID] = []
    failed: list[UUID] = []

    provider = get_email_provider() if body.channel == "email" else get_sms_provider()

    for cid in body.contact_ids:
        contact = contact_map.get(cid)
        if contact is None:
            skipped.append(cid)
            continue

        if body.channel == "email":
            if not contact.consent_email or not contact.email:
                skipped.append(cid)
                continue
            try:
                await provider.send_email(  # type: ignore[union-attr]
                    contact.email,
                    body.subject or "",
                    body.body,
                    body_text=body.body_text or "",
                    team_id=user.team_id,
                    idempotency_key=str(_uuid.uuid4()),
                )
                sent.append(cid)
            except Exception:
                failed.append(cid)
        else:
            if not contact.consent_sms or not contact.phone:
                skipped.append(cid)
                continue
            try:
                await provider.send_sms(  # type: ignore[union-attr]
                    contact.phone,
                    body.body,
                    team_id=user.team_id,
                    idempotency_key=str(_uuid.uuid4()),
                )
                sent.append(cid)
            except Exception:
                failed.append(cid)

    return CampaignSendResponse(sent=sent, skipped=skipped, failed=failed)
