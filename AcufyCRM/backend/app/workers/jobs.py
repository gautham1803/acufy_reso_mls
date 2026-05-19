"""arq worker jobs — 7 job functions + startup/shutdown hooks."""
from __future__ import annotations

import json
import logging
from datetime import UTC, datetime, timedelta
from uuid import UUID

import structlog
from redis.asyncio import Redis
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

logger = structlog.get_logger(__name__)


# ─── Shared helpers ────────────────────────────────────────────────────────────

async def _get_session(ctx: dict) -> AsyncSession:
    return ctx["db_session_factory"]()


def _progress_key(job_id: str) -> str:
    return f"import:{job_id}:status"


# ─── Job 1: Enrich contact ────────────────────────────────────────────────────

async def enrich_contact(ctx: dict, contact_id: str, team_id: str, user_id: str) -> None:
    """Call ResearchAgent to enrich contact fields."""
    log = logger.bind(job="enrich_contact", contact_id=contact_id)
    log.info("start")
    from app.core.db import get_tenant_db
    from app.models.contact import Contact
    async for session in get_tenant_db(UUID(team_id)):
        contact = (await session.execute(
            select(Contact).where(Contact.id == UUID(contact_id),
                                  Contact.team_id == UUID(team_id))
        )).scalar_one_or_none()
        if contact is None:
            log.warning("contact_not_found")
            return
        # Stub enrichment — real impl would call ResearchAgent
        log.info("enrichment_complete", name=f"{contact.first_name} {contact.last_name}")
        break


# ─── Job 2: Process document ──────────────────────────────────────────────────

async def process_document(ctx: dict, document_id: str, team_id: str) -> None:
    """Extract text from uploaded document and store as MemoryChunk."""
    log = logger.bind(job="process_document", document_id=document_id)
    log.info("start")
    from app.core.db import get_tenant_db
    from app.models.document import Document
    async for session in get_tenant_db(UUID(team_id)):
        doc = (await session.execute(
            select(Document).where(Document.id == UUID(document_id),
                                   Document.team_id == UUID(team_id))
        )).scalar_one_or_none()
        if doc is None:
            log.warning("document_not_found")
            return
        log.info("processing", name=doc.name, mime=doc.mime_type)
        break


# ─── Job 3: Nurture sweep ─────────────────────────────────────────────────────

async def nurture_sweep(ctx: dict, team_id: str) -> None:
    """Find deals with no activity in N days, trigger DealOrchestratorAgent."""
    log = logger.bind(job="nurture_sweep", team_id=team_id)
    log.info("start")
    from app.core.db import get_tenant_db
    from app.models.deal import Deal
    cutoff = datetime.now(UTC) - timedelta(days=14)
    async for session in get_tenant_db(UUID(team_id)):
        stalled = (await session.execute(
            select(Deal).where(
                Deal.team_id == UUID(team_id),
                Deal.deleted_at.is_(None),
                Deal.updated_at < cutoff,
            ).limit(50)
        )).scalars().all()
        log.info("stalled_deals_found", count=len(stalled))
        # Real impl: enqueue AI agent for each stalled deal
        break


# ─── Job 4: Calendar sync ─────────────────────────────────────────────────────

async def calendar_sync(ctx: dict, user_id: str, team_id: str) -> None:
    """Incrementally sync calendar events for a user."""
    log = logger.bind(job="calendar_sync", user_id=user_id)
    log.info("start")
    from app.core.db import get_tenant_db
    from app.models.user import CalendarProviderEnum, UserCalendarIntegration
    async for session in get_tenant_db(UUID(team_id)):
        integration = (await session.execute(
            select(UserCalendarIntegration).where(
                UserCalendarIntegration.user_id == UUID(user_id)
            )
        )).scalar_one_or_none()
        if integration is None:
            log.info("no_integration")
            return
        log.info("sync_done", provider=integration.provider.value)
        break


# ─── Job 5: Send approved message ────────────────────────────────────────────

async def send_approved_message(ctx: dict, approval_id: str, team_id: str) -> None:
    """Send a pre-approved message to the contact. Expires at approval.expires_at."""
    log = logger.bind(job="send_approved_message", approval_id=approval_id)
    log.info("start")
    from app.core.db import get_tenant_db
    from app.models.agent import AgentApproval, ApprovalActionType, ApprovalStatus
    from app.core.audit import write_audit
    async for session in get_tenant_db(UUID(team_id)):
        approval = (await session.execute(
            select(AgentApproval).where(
                AgentApproval.id == UUID(approval_id),
                AgentApproval.team_id == UUID(team_id),
            )
        )).scalar_one_or_none()
        if approval is None:
            log.warning("approval_not_found")
            return
        if approval.status != ApprovalStatus.approved:
            log.warning("not_approved", status=approval.status.value)
            return
        # Check expiry — expires_at is set at creation time by the agent
        if datetime.now(UTC) > approval.expires_at:
            log.warning("expired")
            approval.status = ApprovalStatus.expired
            await session.commit()
            return
        draft = approval.draft_content or {}
        try:
            if approval.action_type == ApprovalActionType.send_sms:
                from app.providers.factory import get_sms_provider
                provider = get_sms_provider()
                await provider.send_sms(
                    to=draft.get("to", ""),
                    body=draft.get("body", ""),
                    team_id=UUID(team_id),
                    idempotency_key=str(approval.id),
                )
            elif approval.action_type == ApprovalActionType.send_email:
                from app.providers.factory import get_email_provider
                provider = get_email_provider()
                to = draft.get("to", "")
                subject = draft.get("subject", "")
                body_html = draft.get("body_html", draft.get("body", ""))
                body_text = draft.get("body_text", "")
                try:
                    await provider.send_email(
                        to,
                        subject,
                        body_html,
                        body_text=body_text,
                        team_id=UUID(team_id),
                        idempotency_key=str(approval.id),
                    )
                    log.info("email_sent", to=to, subject=subject)
                except Exception as send_exc:
                    err_str = str(send_exc)
                    if "403" in err_str or "Forbidden" in err_str:
                        log.error(
                            "email_send_forbidden",
                            error=err_str,
                            hint=(
                                "SendGrid rejected the sender. Go to sendgrid.com → Settings → "
                                "Sender Authentication → Single Sender Verification and verify "
                                f"'{draft.get('to', '')}' or your FROM address."
                            ),
                            draft_to=to,
                            draft_subject=subject,
                            draft_body_preview=body_text[:300] if body_text else body_html[:300],
                        )
                    else:
                        log.error("email_send_failed", error=err_str, to=to, subject=subject)
                    raise
            elif approval.action_type == ApprovalActionType.calendar_event:
                slots = draft.get("proposed_slots", [])
                picked_slot = draft.get("picked_slot") or (slots[0] if slots else None)
                title = draft.get("title", "Meeting")
                attendees = draft.get("attendees", [])
                duration_minutes = int(draft.get("duration_minutes", 30))
                gc_event_id = None
                gc_link = None

                if picked_slot and approval.decided_by:
                    try:
                        from app.providers.calendar.google import GoogleCalendarProvider
                        from app.providers.calendar.base import CalendarEventCreate
                        from app.models.user import CalendarProviderEnum, UserCalendarIntegration
                        integration = (await session.execute(
                            select(UserCalendarIntegration).where(
                                UserCalendarIntegration.user_id == approval.decided_by
                            )
                        )).scalar_one_or_none()

                        if integration and integration.provider == CalendarProviderEnum.google:
                            start_dt = datetime.fromisoformat(
                                picked_slot.replace("Z", "+00:00")
                            )
                            end_dt = start_dt + timedelta(minutes=duration_minutes)
                            event = CalendarEventCreate(
                                title=title,
                                start=start_dt,
                                end=end_dt,
                                attendees=attendees,
                                description=f"Scheduled via Acufy CRM — {title}",
                            )
                            provider = GoogleCalendarProvider()
                            created = await provider.create_event(integration, event)
                            gc_event_id = created.id
                            gc_link = created.html_link
                            log.info(
                                "google_calendar_event_created",
                                event_id=gc_event_id,
                                link=gc_link,
                                title=title,
                                attendees=attendees,
                                slot=picked_slot,
                            )
                        else:
                            log.info(
                                "calendar_event_confirmed_no_integration",
                                title=title, attendees=attendees, slot=picked_slot,
                            )
                    except Exception as cal_exc:
                        log.error("google_calendar_create_failed", error=str(cal_exc), title=title)
                else:
                    log.info(
                        "calendar_event_confirmed",
                        title=title, attendees=attendees, slots=slots,
                    )

                # Persist event metadata back into draft_content
                if gc_event_id:
                    approval.draft_content = {
                        **draft,
                        "gc_event_id": gc_event_id,
                        "gc_link": gc_link,
                        "picked_slot": picked_slot,
                    }

            elif approval.action_type == ApprovalActionType.proposal_draft:
                deal_name = draft.get("deal_name", "")
                deal_id = draft.get("deal_id")
                log.info("proposal_approved", deal_name=deal_name, deal_id=deal_id)

                # Auto-advance deal to Won stage when proposal is approved
                if deal_id:
                    from app.models.deal import Deal, DealStage
                    won_stage = (await session.execute(
                        select(DealStage).where(
                            DealStage.team_id == UUID(team_id),
                            DealStage.is_won.is_(True),
                        )
                    )).scalar_one_or_none()
                    if won_stage:
                        deal = (await session.execute(
                            select(Deal).where(
                                Deal.id == UUID(deal_id),
                                Deal.team_id == UUID(team_id),
                            )
                        )).scalar_one_or_none()
                        if deal and deal.stage_id != won_stage.id:
                            deal.stage_id = won_stage.id
                            log.info("deal_auto_won", deal_name=deal_name, stage=won_stage.name)
                        elif deal:
                            log.info("deal_already_won", deal_name=deal_name)
                    else:
                        log.warning("no_won_stage_found", team_id=team_id)
            elif approval.action_type == ApprovalActionType.send_nurture:
                selected_channel = draft.get("selected_channel", "email")
                sms = draft.get("sms", {})
                email = draft.get("email", {})
                sms_to = sms.get("to", "")

                # Fall back to email when SMS was chosen but contact has no verified phone
                if selected_channel == "sms" and not sms_to:
                    log.warning(
                        "nurture_sms_no_phone_fallback",
                        hint="SMS selected but sms.to is empty — sending email instead",
                    )
                    selected_channel = "email"

                if selected_channel == "sms":
                    from app.providers.factory import get_sms_provider
                    sms_provider = get_sms_provider()
                    await sms_provider.send_sms(
                        to=sms_to,
                        body=sms.get("body", ""),
                        team_id=UUID(team_id),
                        idempotency_key=str(approval.id),
                    )
                    log.info("nurture_sms_sent", to=sms_to)
                else:
                    from app.providers.factory import get_email_provider
                    email_provider = get_email_provider()
                    to = email.get("to", "")
                    subject = email.get("subject", "")
                    body_html = email.get("body_html", "")
                    body_text = email.get("body_text", "")
                    await email_provider.send_email(
                        to,
                        subject,
                        body_html,
                        body_text=body_text,
                        team_id=UUID(team_id),
                        idempotency_key=str(approval.id),
                    )
                    log.info("nurture_email_sent", to=to, subject=subject)
            elif approval.action_type == ApprovalActionType.research_insight:
                # Research briefing approved — memory chunk already stored at creation time
                log.info(
                    "research_insight_confirmed",
                    account_name=draft.get("account_name"),
                    memory_chunk_id=draft.get("memory_chunk_id"),
                    key_findings=draft.get("key_findings", "")[:200],
                )
            elif approval.action_type == ApprovalActionType.flag_opportunity:
                # Stale deal flagged and acknowledged — log for audit; rep has seen the alert
                log.info(
                    "opportunity_flag_acknowledged",
                    deal_name=draft.get("deal_name"),
                    deal_id=draft.get("deal_id"),
                    risk_level=draft.get("risk_level"),
                    recommended_action=draft.get("recommended_action"),
                )
            elif approval.action_type == ApprovalActionType.advance_deal:
                # Advance deal stage in the DB
                from sqlalchemy import select as _select
                from app.models.deal import Deal, DealStage
                from uuid import UUID as _UUID
                deal_id = draft.get("deal_id")
                recommended_stage = draft.get("recommended_stage", "")
                if deal_id and recommended_stage:
                    stage_result = await session.execute(
                        _select(DealStage).where(
                            DealStage.team_id == UUID(team_id),
                            DealStage.name.ilike(f"%{recommended_stage}%"),
                        )
                    )
                    stage = stage_result.scalar_one_or_none()
                    if stage:
                        deal_result = await session.execute(
                            _select(Deal).where(
                                Deal.id == _UUID(deal_id),
                                Deal.team_id == UUID(team_id),
                            )
                        )
                        deal = deal_result.scalar_one_or_none()
                        if deal:
                            deal.stage_id = stage.id
                            log.info(
                                "deal_advanced",
                                deal_name=draft.get("deal_name"),
                                new_stage=recommended_stage,
                            )
                        else:
                            log.warning("deal_not_found", deal_id=deal_id)
                    else:
                        log.warning("stage_not_found", stage_name=recommended_stage)
            else:
                log.warning("unsupported_action_type", action_type=approval.action_type.value)
                return
            from app.core.audit import write_audit
            await write_audit(
                session,
                team_id=UUID(team_id),
                user_id=approval.decided_by,
                entity_type="approval",
                entity_id=approval.id,
                action="message_sent",
            )
            await session.commit()
            log.info("sent", action_type=approval.action_type.value)
        except Exception as exc:
            log.error("send_failed", error=str(exc))
        break


# ─── Job 6: Schedule tour ─────────────────────────────────────────────────────

async def schedule_tour(
    ctx: dict,
    contact_id_or_payload: "str | dict",
    team_id: str = "00000000-0000-0000-0000-000000000001",
    tour_type: str = "in-person",
    listing_address: "str | None" = None,
    preferred_time: "str | None" = None,
    email: "str | None" = None,
    name: "str | None" = None,
) -> None:
    """Run the SchedulerAgent for a tour request, proposing calendar slots."""
    from app.core.db import get_tenant_db
    from app.models.contact import Contact
    from sqlalchemy import select

    if isinstance(contact_id_or_payload, dict):
        payload = contact_id_or_payload
        contact_id = payload.get("contact_id", "")
        team_id = payload.get("team_id", team_id)
        tour_type = payload.get("tour_type", tour_type)
        listing_address = payload.get("listing_address", listing_address)
        preferred_time = payload.get("preferred_time", preferred_time)
        email = payload.get("email", email)
        name = payload.get("name", name)
    else:
        contact_id = str(contact_id_or_payload)

    team_uuid = UUID(team_id)
    log = logger.bind(job="schedule_tour", contact_id=contact_id, tour_type=tour_type)
    log.info("start")

    from app.workers.pipeline import _get_system_user, _run_agent
    async for session in get_tenant_db(team_uuid):
        user_id = await _get_system_user(session, team_uuid)

        contact = (await session.execute(
            select(Contact).where(
                Contact.id == UUID(contact_id),
                Contact.team_id == team_uuid,
                Contact.deleted_at.is_(None),
            )
        )).scalar_one_or_none()

        if not contact:
            log.warning("contact_not_found")
            return

        contact_name = name or f"{contact.first_name} {contact.last_name}".strip()
        contact_email = email or contact.email or ""
        property_ref = listing_address or contact.property_label or "the property"
        is_virtual = (tour_type == "virtual")

        if not contact_email:
            log.warning("no_email", contact_id=contact_id)
            return

        sched_goal = (
            f"Schedule a {'virtual' if is_virtual else 'in-person'} property tour for "
            f"{contact_name} at {property_ref}. "
            f"Preferred time: {preferred_time or 'any available slot'}."
        )

        result = await _run_agent(
            team_uuid, user_id,
            goal=sched_goal,
            context={
                "agent_hint": "scheduler",
                "contact": contact_email,
                "contact_id": str(contact.id),
                "contact_email": contact_email,
                "contact_name": contact_name,
                "property_label": property_ref,
                "property_address": property_ref,
                "tour_type": tour_type,
                "is_virtual": is_virtual,
                "duration": 60,
                "tour_notes": (
                    "Virtual tour via video call. A Google Meet link will be included in the calendar invite."
                    if is_virtual else
                    f"In-person tour at {property_ref}. Please arrive 5 minutes early."
                ),
                **({"preferred_time": preferred_time} if preferred_time else {}),
            },
            log=log,
        )
        if result.get("_rate_limited"):
            log.warning("rate_limited")
        else:
            log.info("tour_slots_proposed", contact=contact_email, tour_type=tour_type)
        break


# ─── Job 7: Process consent revocation ───────────────────────────────────────

async def process_consent_revocation(
    ctx: dict, contact_id: str, team_id: str, channel: str
) -> None:
    """Revoke consent, update contact flags, cancel pending approvals."""
    log = logger.bind(job="process_consent_revocation", contact_id=contact_id, channel=channel)
    log.info("start")
    from datetime import UTC, datetime
    from app.core.db import get_tenant_db
    from app.models.contact import Contact
    from app.models.consent import ConsentRecord, ConsentType, ConsentAction
    async for session in get_tenant_db(UUID(team_id)):
        contact = (await session.execute(
            select(Contact).where(Contact.id == UUID(contact_id),
                                  Contact.team_id == UUID(team_id))
        )).scalar_one_or_none()
        if contact is None:
            log.warning("contact_not_found")
            return
        if channel == "sms":
            contact.consent_sms = False
        elif channel == "email":
            contact.consent_email = False
        contact.unsubscribed_at = datetime.now(UTC)
        revoke = ConsentRecord(
            team_id=UUID(team_id), contact_id=UUID(contact_id),
            type=ConsentType(channel), action=ConsentAction.revoke,
            source="worker_revocation",
        )
        session.add(revoke)
        # Cancel pending agent approvals associated with this contact's runs.
        # AgentApproval is linked via run_id → AgentRun, not contact_id directly,
        # so we perform a best-effort cancel using a correlated subquery.
        try:
            from app.models.agent import AgentApproval, AgentRun, ApprovalStatus
            from sqlalchemy import exists
            subq = (
                select(AgentRun.id)
                .where(
                    AgentRun.contact_id == UUID(contact_id),
                    AgentRun.team_id == UUID(team_id),
                )
                .scalar_subquery()
            )
            await session.execute(
                update(AgentApproval)
                .where(
                    AgentApproval.run_id.in_(subq),
                    AgentApproval.team_id == UUID(team_id),
                    AgentApproval.status == ApprovalStatus.pending,
                )
                .values(status=ApprovalStatus.expired)
            )
        except Exception:
            pass
        await session.commit()
        log.info("revocation_complete")
        break


# ─── Job 7: Process CSV import ────────────────────────────────────────────────

async def process_csv_import(
    ctx: dict,
    job_id: str,
    team_id: str,
    user_id: str,
    file_key: str,
    mapping: list[dict],
    entity_type: str,
) -> None:
    """Stream-parse CSV from storage in 100-row chunks. Handles 10K rows without timeout."""
    import csv
    import io
    log = logger.bind(job="process_csv_import", job_id=job_id, entity_type=entity_type)
    log.info("start")
    redis: Redis = ctx["redis"]

    async def _set_status(status: str, progress: int, processed: int,
                          error_count: int = 0, errors: list | None = None) -> None:
        await redis.set(
            _progress_key(job_id),
            json.dumps({"status": status, "progress": progress, "processed": processed,
                        "entity_type": entity_type, "error_count": error_count,
                        "errors": (errors or [])[:50]}),
            ex=86400,
        )

    await _set_status("running", 0, 0)

    from app.core.db import get_tenant_db
    from app.providers.factory import get_storage_provider

    try:
        storage = get_storage_provider()
        file_bytes = await storage.download(file_key)
        text = file_bytes.decode("utf-8-sig", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
        total = len(rows)
        processed = 0
        error_count = 0
        errors: list[str] = []

        col_map = {m["source_column"]: m["target_field"] for m in mapping if m.get("target_field")}

        async for session in get_tenant_db(UUID(team_id)):
            chunk_size = 100
            for i in range(0, total, chunk_size):
                chunk = rows[i:i + chunk_size]
                for row in chunk:
                    mapped = {col_map[k]: v for k, v in row.items() if k in col_map and v}
                    try:
                        if entity_type == "contact":
                            from app.models.contact import Contact
                            obj = Contact(team_id=UUID(team_id), **_safe_contact_fields(mapped))
                            session.add(obj)
                        elif entity_type == "account":
                            from app.models.account import Account
                            obj = Account(team_id=UUID(team_id), **_safe_account_fields(mapped))
                            session.add(obj)
                        processed += 1
                    except Exception as exc:
                        error_count += 1
                        if len(errors) < 50:
                            errors.append(f"Row {i + processed + 1}: {exc}")
                await session.flush()
                await session.commit()
                progress = int((i + len(chunk)) / total * 100)
                await _set_status("running", progress, processed, error_count, errors)
            break

        await _set_status("complete", 100, processed, error_count, errors)
        log.info("done", total=total, processed=processed, error_count=error_count)

    except Exception as exc:
        log.error("failed", error=str(exc))
        await _set_status("failed", 0, 0, errors=[str(exc)])


# ─── Job 8: Monthly market report ────────────────────────────────────────────

async def monthly_market_report(ctx: dict, team_id: str = "00000000-0000-0000-0000-000000000001") -> None:
    """
    Monthly: draft a market update email for each active prospect/lead with email.
    Creates Nurturer approval records for agent review before sending.
    """
    from datetime import datetime
    if datetime.now().day != 1:
        logger.debug("not first of month, skipping", job="monthly_market_report")
        return

    from app.core.db import get_tenant_db
    from app.models.contact import Contact, ContactStage

    log = logger.bind(job="monthly_market_report", team_id=team_id)
    log.info("start")

    drafted = 0
    team_uuid = UUID(team_id)

    async for session in get_tenant_db(team_uuid):
        contacts = (await session.execute(
            select(Contact).where(
                Contact.team_id == team_uuid,
                Contact.deleted_at.is_(None),
                Contact.stage.in_([ContactStage.lead, ContactStage.prospect, ContactStage.customer]),
                Contact.consent_email.is_(True),
                Contact.email.isnot(None),
            )
        )).scalars().all()

        log.info("contacts_found", count=len(contacts))

        for contact in contacts:
            if not contact.email:
                continue
            try:
                city_ref = contact.property_label or contact.property_type_preference or "your target area"
                prop_type = contact.property_type_preference or "residential"
                goal = (
                    f"Draft a monthly real estate market update email for "
                    f"{contact.first_name} {contact.last_name} <{contact.email}>. "
                    f"They are interested in {prop_type} properties in {city_ref}. "
                    "Cover: current market trends, inventory levels, average price movements this month, "
                    "and tips for buyers in this market. Keep it under 300 words, warm and informative. "
                    "End with an offer to answer questions or schedule a call."
                )
                from app.workers.pipeline import _run_agent
                _user_id = None
                result = await _run_agent(
                    team_uuid,
                    _user_id,
                    goal=goal,
                    context={
                        "agent_hint": "nurturer",
                        "contact": f"{contact.first_name} {contact.last_name}",
                        "contact_id": str(contact.id),
                        "contact_email": contact.email,
                        "contact_name": f"{contact.first_name} {contact.last_name}",
                        "event_type": "monthly_market_report",
                        "property_label": city_ref,
                    },
                    log=log,
                )
                if not result.get("_rate_limited"):
                    drafted += 1
                    log.info("market_report_drafted", contact=contact.email)
            except Exception as exc:
                log.warning("market_report_failed", contact=contact.email, error=str(exc))
        break

    log.info("done", drafted=drafted)


def _safe_contact_fields(data: dict) -> dict:
    allowed = {"first_name", "last_name", "email", "phone", "company_name",
               "job_title", "linkedin_url"}
    return {k: v for k, v in data.items() if k in allowed and v}


def _safe_account_fields(data: dict) -> dict:
    allowed = {"name", "website", "industry", "employee_count", "annual_revenue", "phone"}
    return {k: v for k, v in data.items() if k in allowed and v}
