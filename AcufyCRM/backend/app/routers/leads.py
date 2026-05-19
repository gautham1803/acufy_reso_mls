"""Leads router — inbound lead capture (public) + authenticated list/create."""
from __future__ import annotations

from decimal import Decimal
from typing import Any
from uuid import UUID

import structlog
from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request
from fastapi import status as http_status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth.dependencies import AuthUser, TenantDB, verify_ingest_api_key
from app.core.config import settings
from app.core.db import get_db, get_mls_db, get_tenant_db
from app.events.bus import publish
from app.events.types import LEAD_CREATED
from app.models.account import Account
from app.models.contact import Contact, ContactStage
from app.models.deal import Deal, DealStage
from app.schemas.common import Page
from app.schemas.contacts import ContactCreate, ContactOut
from app.services import contacts as contact_svc

logger: structlog.BoundLogger = structlog.get_logger(__name__)

_DEFAULT_TEAM_ID = UUID(settings.default_tenant_id)

router = APIRouter(prefix="/leads", tags=["Leads"])


# ── Ingest payload schema ─────────────────────────────────────────────────────
class LeadIngestPayload(BaseModel):
    acufy_user_id: int | None = None
    event_type: str = Field(
        ...,
        description=(
            "tour_request | saved_property | multiple_views | sign_up | "
            "post_for_sale | agent_listing_request"
        ),
    )
    tour_type: str | None = None  # virtual | in-person
    listing_id: int | None = None
    listing_key: str | None = None
    listing_address: str | None = None
    listing_city: str | None = None   # city for the property (user-submitted or MLS)
    listing_price: int | None = None  # asking/sale price for user-submitted listings
    preferred_date: str | None = None  # ISO date string YYYY-MM-DD
    preferred_time: str | None = None  # Selected tour time slot e.g. "9:00 AM – 11:00 AM"
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    budget_min: int | None = None
    budget_max: int | None = None
    timeline_months: int | None = None
    property_type_preference: str | None = None


@router.get("", response_model=Page[ContactOut])
async def list_leads(
    db: TenantDB,
    user: AuthUser,
    cursor: str | None = Query(None),
    limit: int = Query(50),
    sort_by: str = Query("created_at"),
    sort_dir: str = Query("desc"),
    owner_user_id: UUID | None = Query(None),
    q: str | None = Query(None),
):
    result = await contact_svc.list_contacts(
        db, user.team_id,
        cursor=cursor, limit=limit, sort_by=sort_by, sort_dir=sort_dir,
        owner_user_id=owner_user_id, q=q, stage="lead",
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.post("", response_model=ContactOut, status_code=http_status.HTTP_201_CREATED)
async def create_lead(body: ContactCreate, db: TenantDB, user: AuthUser):
    return await contact_svc.create_contact(db, user.team_id, user.user_id, body)


@router.post("/inbound", response_model=ContactOut, status_code=http_status.HTTP_201_CREATED)
async def inbound_lead(
    request: Request,
    body: ContactCreate,
    x_team_api_key: str | None = Header(None),
):
    """Public endpoint for external lead forms/integrations.
    Requires X-Team-Api-Key header to identify the team.
    """
    if not x_team_api_key:
        raise HTTPException(http_status.HTTP_401_UNAUTHORIZED, detail="X-Team-Api-Key header required")

    # Look up team by API key (no auth token needed here)
    from app.models.team import Team
    from app.core.db import get_db as get_plain_db
    async for plain_db in get_plain_db():
        team = (await plain_db.execute(
            select(Team).where(Team.api_key == x_team_api_key)
        )).scalar_one_or_none()
        break

    if not team:
        raise HTTPException(http_status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")

    async for tenant_db in __import__("app.core.db", fromlist=["get_tenant_db"]).get_tenant_db(team.id):
        contact = await contact_svc.create_contact(tenant_db, team.id, team.id, body)
        # Publish event
        from app.core.redis import get_redis_pool
        redis = await get_redis_pool()
        await publish(redis, LEAD_CREATED, {"contact_id": str(contact.id),
                                            "team_id": str(team.id)}, team_id=team.id)
        return contact


# ── Helpers ───────────────────────────────────────────────────────────────────

_AGENT_QUERY = text("""
    SELECT m.member_full_name AS agent_name, m.member_email AS agent_email,
           LOWER(COALESCE(p.standard_status, 'active')) AS mls_status,
           COALESCE(p.unparsed_address,
               CONCAT_WS(' ', p.street_number, p.street_name)) AS address,
           COALESCE(p.city, '')               AS city,
           COALESCE(p.state_or_province, '')  AS state,
           COALESCE(p.list_price, 0)          AS list_price,
           med.media_url                      AS photo_url,
           COALESCE(p.bedrooms_total, 0)      AS beds,
           COALESCE(p.bathrooms_total_integer, 0) AS baths,
           COALESCE(p.living_area, 0)         AS sqft,
           COALESCE(p.property_sub_type, p.property_type, '') AS property_type,
           p.id                               AS listing_id
    FROM property p
    LEFT JOIN contact_listings cl
           ON cl.listing = p.id
          AND LOWER(cl.contact_listing_preference) LIKE '%listingagent%'
    LEFT JOIN member m ON m.id = cl.contact
    LEFT JOIN media med
           ON med.resource_record_key = p.listing_key
          AND med.preferred_photo_yn = true
    WHERE p.id = :listing_id
    LIMIT 1
""")

_MLS_TO_STAGE = {
    "active":      "Active Search",
    "pending":     "Under Contract",
    "closed":      "Closed Won",
    "sold":        "Closed Won",
    "foreclosure": "Closed Lost",
    "reo":         "Closed Lost",
}


async def _resolve_agent(listing_id: int) -> dict[str, Any]:
    """Query MLS DB for listing agent name and property address."""
    try:
        async for mls in get_mls_db():
            row = (await mls.execute(_AGENT_QUERY, {"listing_id": listing_id})).mappings().first()
            if row:
                return dict(row)
            break
    except Exception as exc:
        logger.warning("ingest.mls_lookup_failed", listing_id=listing_id, error=str(exc))
    return {}


async def _get_or_create_account(db: Any, team_id: UUID, agent_name: str | None) -> UUID | None:
    """Find or create a CRM Account for the listing agent."""
    name = (agent_name or "").strip() or "MLS Listing Agent"
    existing = (await db.execute(
        select(Account).where(Account.team_id == team_id, Account.name == name)
    )).scalar_one_or_none()
    if existing:
        return existing.id
    account = Account(team_id=team_id, name=name, industry="Real Estate")
    db.add(account)
    await db.flush()
    return account.id


_DEFAULT_STAGES = [
    ("Lead",            1,  10, False, False, "#94a3b8"),
    ("Pre-Qualified",   2,  20, False, False, "#f59e0b"),
    ("Active Search",   3,  35, False, False, "#3b82f6"),
    ("Offer Made",      4,  50, False, False, "#8b5cf6"),
    ("Under Contract",  5,  65, False, False, "#ec4899"),
    ("Inspection",      6,  75, False, False, "#f97316"),
    ("Financing",       7,  85, False, False, "#06b6d4"),
    ("Clear to Close",  8,  95, False, False, "#10b981"),
    ("Closed Won",      9, 100, True,  False, "#22c55e"),
    ("Closed Lost",    10,   0, False, True,  "#ef4444"),
]


async def _upsert_deal(
    db: Any,
    team_id: UUID,
    contact_id: UUID,
    account_id: UUID | None,
    listing_address: str,
    price: int,
    mls_status: str,
    contact_stage: ContactStage,
    agent_info: dict[str, Any] | None = None,
) -> None:
    """Create or update the deal for this property, keyed by address."""
    stage_rows = (await db.execute(
        select(DealStage).where(DealStage.team_id == team_id, DealStage.deleted_at.is_(None))
    )).scalars().all()

    if not stage_rows:
        for name, pos, prob, is_won, is_lost, color in _DEFAULT_STAGES:
            db.add(DealStage(
                team_id=team_id, name=name, position=pos, probability=prob,
                is_won=is_won, is_lost=is_lost, color=color,
            ))
        await db.flush()
        stage_rows = (await db.execute(
            select(DealStage).where(DealStage.team_id == team_id, DealStage.deleted_at.is_(None))
        )).scalars().all()

    stage_by_name = {s.name.lower(): s for s in stage_rows}

    # Closed deals always land in the terminal stage regardless of contact stage
    if mls_status in ("closed", "sold"):
        stage_name = "closed won"
    elif mls_status in ("foreclosure", "reo"):
        stage_name = "closed lost"
    else:
        # Map MLS status first; fall back to contact-stage-based default
        mapped = _MLS_TO_STAGE.get(mls_status, "")
        if mapped:
            stage_name = mapped.lower()
        elif contact_stage == ContactStage.prospect:
            # Prospects have moved past initial inquiry — put them in Pre-Qualified
            stage_name = "pre-qualified"
        elif contact_stage == ContactStage.customer:
            stage_name = "clear to close"
        else:
            stage_name = "lead"
    stage = (
        stage_by_name.get(stage_name)
        or stage_by_name.get("lead")
        or next(iter(stage_by_name.values()), None)
    )
    if not stage:
        return

    addr_key = listing_address.lower().strip()
    existing = (await db.execute(
        select(Deal).where(
            Deal.team_id == team_id,
            Deal.deleted_at.is_(None),
            Deal.property_label.ilike(listing_address),
        )
    )).scalar_one_or_none()

    # Build custom_fields from MLS agent_info if available
    new_cf: dict[str, Any] = {}
    if agent_info:
        new_cf = {
            "mls_listing_id": agent_info.get("listing_id"),
            "beds":           int(agent_info.get("beds") or 0),
            "baths":          int(agent_info.get("baths") or 0),
            "sqft":           int(agent_info.get("sqft") or 0),
            "property_type":  agent_info.get("property_type") or "",
        }
        if agent_info.get("photo_url"):
            new_cf["photo_url"] = agent_info["photo_url"]

    if existing:
        existing.stage_id = stage.id
        existing.contact_id = contact_id
        if account_id:
            existing.account_id = account_id
        if price:
            existing.amount = Decimal(price)
        if new_cf:
            existing.custom_fields = {**(existing.custom_fields or {}), **new_cf}
    else:
        from app.models.user import User
        sys_user = (await db.execute(
            select(User.id).where(User.team_id == team_id).limit(1)
        )).scalar_one_or_none()
        if not sys_user:
            return  # cannot create deal without a valid owner user
        deal = Deal(
            team_id=team_id,
            name=listing_address,
            amount=Decimal(price) if price else None,
            stage_id=stage.id,
            contact_id=contact_id,
            account_id=account_id,
            owner_user_id=sys_user,
            property_label=listing_address,
            probability=stage.probability,
            custom_fields=new_cf or None,
        )
        db.add(deal)


# ── Notification helper ───────────────────────────────────────────────────────
_BEHAVIOR_TITLES = {
    "saved_property":         ("Saved a Property",         "info",   "normal"),
    "multiple_views":         ("Repeatedly Viewed a Property", "behavior", "normal"),
    "tour_request":           ("Requested a Tour",         "lead",   "normal"),
    "sign_up":                ("New Sign-Up",              "lead",   "normal"),
    "post_for_sale":          ("Listed a Property for Sale", "lead", "high"),
    "agent_listing_request":  ("Wants Agent Help to Sell", "alert",  "high"),
}


async def _create_agent_notifications(
    db: Any,
    team_id: UUID,
    contact_id: UUID,
    event_type: str,
    user_name: str | None,
    user_email: str | None,
    city: str | None,
    address: str | None,
    price: int | None,
    listing_id: int | None,
) -> None:
    """Create in-app notifications for every agent in the team whose managed_cities
    includes *city* (or all agents when managed_cities is NULL / empty)."""
    try:
        from app.models.notification import Notification
        from app.models.user import User
        title_template, ntype, priority = _BEHAVIOR_TITLES.get(
            event_type, ("New Lead Activity", "info", "normal")
        )
        city_lc = (city or "").strip().lower()
        agents = (await db.execute(
            select(User).where(User.team_id == team_id, User.is_active == True)  # noqa: E712
        )).scalars().all()

        who = user_name or user_email or "A user"
        title = f"{who} — {title_template}"
        parts = []
        if address:
            parts.append(address)
        if city:
            parts.append(city)
        if price:
            parts.append(f"${price:,}")
        body = " · ".join(parts) if parts else None

        metadata: dict[str, Any] = {
            "event_type": event_type,
            "user_name": user_name,
            "user_email": user_email,
            "city": city,
            "address": address,
            "price": price,
            "listing_id": listing_id,
        }

        for agent in agents:
            cities = agent.managed_cities  # list[str] | None
            if cities and city_lc and city_lc not in [c.lower() for c in cities]:
                continue  # agent doesn't manage this city
            db.add(Notification(
                team_id=str(team_id),
                user_id=str(agent.id),
                title=title,
                body=body,
                notification_type=ntype,
                priority=priority,
                contact_id=str(contact_id),
                metadata_=metadata,
                read=False,
            ))
    except Exception as exc:
        logger.warning("ingest.notification_create_failed", error=str(exc))


# ── AcufyHomes → CRM bridge endpoint ─────────────────────────────────────────
@router.post(
    "/ingest",
    status_code=http_status.HTTP_200_OK,
    dependencies=[Depends(verify_ingest_api_key)],
    summary="Ingest a lead event from AcufyHomes",
)
async def ingest_lead(body: LeadIngestPayload) -> dict[str, Any]:
    """Receive lead events from AcufyHomes backend.

    Creates or updates a Contact, Account (listing agent), and Deal (property).
    Immediately enqueues a qualify_new_lead job that sends the confirmation email.
    Secured by X-CRM-API-Key shared secret.
    """
    team_id = _DEFAULT_TEAM_ID

    # ── Resolve listing agent from MLS DB (non-blocking fallback on error) ────
    agent_info: dict[str, Any] = {}
    if body.listing_id:
        agent_info = await _resolve_agent(body.listing_id)

    agent_name: str | None = agent_info.get("agent_name")
    listing_address: str = (
        body.listing_address
        or ", ".join(p for p in [
            agent_info.get("address", ""),
            agent_info.get("city", ""),
            agent_info.get("state", ""),
        ] if p)
        or "the property"
    )
    mls_status: str = agent_info.get("mls_status", "active")
    list_price: int = int(body.listing_price or agent_info.get("list_price") or 0)
    listing_city: str | None = body.listing_city or agent_info.get("city") or None

    async for db in get_tenant_db(team_id):
        # ── Find or create Account for the listing agent ───────────────────────
        account_id: UUID | None = await _get_or_create_account(db, team_id, agent_name)

        # ── Deduplicate Contact by email ───────────────────────────────────────
        first_name, _, last_name = (body.name or "Unknown").partition(" ")
        last_name = last_name or first_name

        existing: Contact | None = None
        if body.email:
            existing = (await db.execute(
                select(Contact).where(Contact.email == body.email)
            )).scalar_one_or_none()

        if existing:
            if body.phone and not existing.phone:
                existing.phone = body.phone
            if body.budget_min:
                existing.budget_min = Decimal(body.budget_min)
            if body.budget_max:
                existing.budget_max = Decimal(body.budget_max)
            if body.timeline_months:
                existing.timeline_months = body.timeline_months
            if body.property_type_preference:
                existing.property_type_preference = body.property_type_preference
            existing.property_label = listing_address
            existing.lead_source = body.event_type
            existing.acufy_homes_user_id = body.acufy_user_id
            # Always link to the listing agent's account
            if account_id:
                existing.account_id = account_id
            await db.flush()
            contact = existing
            created = False
        else:
            contact = Contact(
                team_id=team_id,
                first_name=first_name,
                last_name=last_name,
                email=body.email,
                phone=body.phone,
                lead_source=body.event_type,
                acufy_homes_user_id=body.acufy_user_id,
                budget_min=Decimal(body.budget_min) if body.budget_min else None,
                budget_max=Decimal(body.budget_max) if body.budget_max else None,
                timeline_months=body.timeline_months,
                property_type_preference=body.property_type_preference,
                property_label=listing_address,
                stage=ContactStage.lead,
                consent_sms=bool(body.phone),
                consent_email=bool(body.email),
                account_id=account_id,
            )
            db.add(contact)
            await db.flush()
            contact = (await db.execute(
                select(Contact).where(Contact.id == contact.id)
            )).scalar_one()
            created = True

        # ── Upsert Deal for this property ──────────────────────────────────────
        try:
            await _upsert_deal(
                db, team_id,
                contact_id=contact.id,
                account_id=account_id,
                listing_address=listing_address,
                price=list_price,
                mls_status=mls_status,
                contact_stage=contact.stage,
                agent_info=agent_info or None,
            )
        except Exception as exc:
            logger.warning("ingest.deal_upsert_failed", error=str(exc))

        # ── Create agent notifications for tracked behaviors ───────────────────
        behavior_events = {
            "saved_property", "multiple_views", "post_for_sale", "agent_listing_request",
        }
        if body.event_type in behavior_events:
            await _create_agent_notifications(
                db, team_id,
                contact_id=contact.id,
                event_type=body.event_type,
                user_name=body.name,
                user_email=body.email,
                city=listing_city,
                address=listing_address if listing_address != "the property" else None,
                price=list_price or None,
                listing_id=body.listing_id,
            )

        # ── Create upcoming tasks for tour requests ────────────────────────────
        # Adds two tasks: the tour itself, and a follow-up 1 day after.
        if body.event_type == "tour_request" and body.preferred_date:
            try:
                from datetime import datetime as _dt, UTC as _UTC, time as _time, timedelta as _td
                from app.models.task import Task, TaskPriority
                from app.models.user import User as _User
                # Parse preferred_date (YYYY-MM-DD or ISO) into a timezone-aware datetime
                try:
                    parsed = _dt.fromisoformat(body.preferred_date)
                except ValueError:
                    parsed = _dt.strptime(body.preferred_date, "%Y-%m-%d")
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=_UTC)
                # If only a date was given, anchor at 10:00 AM local
                if parsed.time() == _time(0, 0):
                    parsed = parsed.replace(hour=10)
                sys_user = (await db.execute(
                    select(_User.id).where(_User.team_id == team_id).limit(1)
                )).scalar_one_or_none()
                if sys_user:
                    lead_label = body.name or body.email or "lead"
                    tour_title = f"Tour: {listing_address}"
                    if body.preferred_time:
                        tour_title += f" @ {body.preferred_time}"
                    db.add(Task(
                        team_id=team_id,
                        title=tour_title,
                        description=f"Tour request from {lead_label}",
                        due_at=parsed,
                        contact_id=contact.id,
                        assigned_to=sys_user,
                        created_by=sys_user,
                        is_ai_proposed=True,
                        priority=TaskPriority.high,
                    ))
                    # Follow-up task: day after the tour, anchored at 10:00 AM
                    followup_due = (parsed + _td(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
                    db.add(Task(
                        team_id=team_id,
                        title=f"Follow up with {lead_label} — {listing_address}",
                        description="Check in after tour, gather feedback, propose next steps.",
                        due_at=followup_due,
                        contact_id=contact.id,
                        assigned_to=sys_user,
                        created_by=sys_user,
                        is_ai_proposed=True,
                        priority=TaskPriority.medium,
                    ))
            except Exception as exc:
                logger.warning("ingest.task_create_failed", error=str(exc))

        await db.commit()
        await db.refresh(contact)

        from app.core.queue import enqueue_job

        # ── qualify_new_lead: only for new contacts, or for non-tour activity ──
        # Returning users who submit a second tour request skip confirmation email
        # and lead qualification — they already exist in the CRM.
        # saved_property / multiple_views always trigger the nurturer regardless.
        if created or body.event_type != "tour_request":
            try:
                await enqueue_job("qualify_new_lead", {
                    "contact_id": str(contact.id),
                    "team_id": str(team_id),
                    "event_type": body.event_type,
                    "tour_type": body.tour_type or "in-person",
                    "listing_id": body.listing_id,
                    "listing_key": body.listing_key,
                    "listing_address": listing_address,
                    "preferred_time": body.preferred_time,
                    "email": body.email,
                    "name": body.name,
                })
            except Exception as exc:
                logger.warning("ingest.enqueue_failed", contact_id=str(contact.id), error=str(exc))

        # ── schedule_tour: every tour request (new or returning user) ──────────
        if body.event_type == "tour_request":
            try:
                await enqueue_job("schedule_tour", {
                    "contact_id": str(contact.id),
                    "team_id": str(team_id),
                    "tour_type": body.tour_type or "in-person",
                    "listing_address": listing_address,
                    "preferred_time": body.preferred_time,
                    "email": body.email,
                    "name": body.name,
                })
            except Exception as exc:
                logger.warning("ingest.schedule_tour_enqueue_failed", contact_id=str(contact.id), error=str(exc))

        logger.info(
            "lead.ingested",
            contact_id=str(contact.id),
            event_type=body.event_type,
            created=created,
            agent=agent_name,
            acufy_user=body.acufy_user_id,
        )
        return {
            "contact_id": str(contact.id),
            "created": created,
            "event_type": body.event_type,
            "agent_account": agent_name,
        }
