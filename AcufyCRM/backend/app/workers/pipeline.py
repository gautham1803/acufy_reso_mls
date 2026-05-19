"""Automated pipeline sweep — runs every 30 min via ARQ cron.

Pipeline stages (per team, per sweep):
  1. Qualify  — LeadQualifierAgent for every unscored lead
  2. Research  — ResearcherAgent for every new prospect
  3. Nurture   — NurturerAgent for every researched prospect
  4. Schedule  — SchedulerAgent for every nurtured prospect (proposes meeting)
  5. Watch     — OpportunityWatchAgent scans all active deals for risk
  6. Orchestrate — DealOrchestratorAgent advances low-risk / engaged deals
  7. Propose   — ProposalAgent for deals in Proposal stage
  8. Auto-approve informational approvals (research_insight, flag_opportunity)
  9. Auto-approve low-risk advance_deal approvals
  10. Auto-close Won — advance deal to Won when proposal is approved
"""
from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

import structlog

logger = structlog.get_logger(__name__)

DEFAULT_TEAM_ID = "00000000-0000-0000-0000-000000000001"
RESCAN_DAYS = 30         # re-run research/nurture after this many days
MAX_PER_STAGE = 3        # max contacts/deals to process per stage per sweep


# ── Helpers ────────────────────────────────────────────────────────────────────

def _get_llm():
    from app.ai.llm import LLMClient
    from app.core.config import settings
    try:
        from langfuse import Langfuse
        lf = Langfuse()
    except Exception:
        lf = None  # type: ignore[assignment]
    return LLMClient(settings=settings, langfuse=lf)


def _serialize(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: _serialize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_serialize(i) for i in obj]
    if hasattr(obj, "model_dump"):
        return _serialize(obj.model_dump(mode="json"))
    if isinstance(obj, UUID):
        return str(obj)
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, datetime):
        return obj.isoformat()
    return obj


def _ts(custom_fields: dict, key: str) -> datetime | None:
    val = (custom_fields or {}).get(key)
    if not val:
        return None
    try:
        return datetime.fromisoformat(val)
    except (ValueError, TypeError):
        return None


async def _get_system_user(session, team_id: UUID) -> UUID:
    from sqlalchemy import select
    from app.models.user import User
    result = await session.execute(
        select(User.id).where(User.team_id == team_id).limit(1)
    )
    uid = result.scalar_one_or_none()
    return uid if uid else team_id


async def _run_agent(
    team_id: UUID,
    user_id: UUID,
    goal: str,
    context: dict,
    log: Any,
) -> dict:
    """Invoke the swarm graph for one agent in its own DB session."""
    from app.core.db import get_tenant_db
    from app.models.agent import AgentRun, AgentRunStatus
    from app.ai.graph import create_swarm_graph
    from app.ai.memory import MemoryService
    from app.ai.types import AgentState

    run_id = uuid.uuid4()
    llm = _get_llm()

    async for session in get_tenant_db(team_id):
        run_record = AgentRun(
            id=run_id,
            team_id=team_id,
            user_id=user_id,
            goal=goal,
            context=context,
            status=AgentRunStatus.running,
            started_at=datetime.now(UTC),
            total_cost_usd=Decimal("0"),
        )
        session.add(run_record)
        await session.commit()

        try:
            memory = MemoryService(session, llm)
            graph = create_swarm_graph(llm, session, memory)
            state = AgentState(
                team_id=team_id,
                user_id=user_id,
                run_id=run_id,
                goal=goal,
                trigger_event="automated_pipeline",
                context=context,
            )
            config = {"configurable": {"thread_id": str(run_id)}}
            result = await graph.ainvoke(state.model_dump(), config=config)

            final_status = result.get("status", "complete")
            run_record.status = (
                AgentRunStatus(final_status)
                if final_status in AgentRunStatus.__members__
                else AgentRunStatus.complete
            )
            run_record.completed_at = datetime.now(UTC)
            run_record.total_cost_usd = Decimal(str(result.get("total_cost_usd", 0)))
            run_record.context = {
                **context,
                "_scratchpad": _serialize(result.get("scratchpad", [])),
                "_current_agent": result.get("current_agent"),
            }
            await session.commit()
            return result
        except Exception as exc:
            err_str = str(exc)
            if "rate_limit" in err_str.lower() or "429" in err_str or "RateLimitError" in type(exc).__name__:
                log.warning("agent_rate_limited", goal=goal, hint="LLM daily quota reached; will retry next sweep")
            else:
                log.error("agent_run_failed", goal=goal, error=err_str)
            run_record.status = AgentRunStatus.failed
            run_record.error = err_str[:500]
            run_record.completed_at = datetime.now(UTC)
            await session.commit()
            return {"_rate_limited": True} if "rate_limit" in err_str.lower() or "429" in err_str else {}
        finally:
            break
    return {}


async def _stamp(session, model_cls, entity_id: UUID, team_id: UUID, key: str, now: datetime) -> None:
    """Merge a pipeline timestamp into custom_fields without clobbering other keys."""
    from sqlalchemy import text
    patch = json.dumps({key: now.isoformat()})
    await session.execute(
        text(
            f"UPDATE {model_cls.__tablename__} "
            "SET custom_fields = custom_fields || CAST(:patch AS jsonb) "
            "WHERE id = :id AND team_id = :team_id"
        ),
        {"patch": patch, "id": str(entity_id), "team_id": str(team_id)},
    )
    await session.commit()


async def _arq_pool():
    from arq import create_pool
    from arq.connections import RedisSettings
    from app.core.config import settings
    return await create_pool(
        RedisSettings.from_dsn(str(settings.redis_url)),
        default_queue_name=settings.arq_queue_name,
    )


# ── Reactive job: qualify a single newly created contact ───────────────────────

async def qualify_new_lead(
    ctx: dict,
    # Accepts either two positional strings OR a single dict payload (legacy call from leads.py)
    contact_id_or_payload: "str | dict",
    team_id: str = DEFAULT_TEAM_ID,
    event_type: str = "sign_up",
    listing_id: "int | None" = None,
    listing_address: "str | None" = None,
    preferred_time: "str | None" = None,
    contact_email: "str | None" = None,
    contact_name: "str | None" = None,
) -> None:
    """Run the lead qualifier agent, send tour confirmation, then nurture saved/viewed leads."""
    from sqlalchemy import select
    from app.core.db import get_tenant_db
    from app.models.contact import Contact

    # Handle both calling conventions
    nurture_goal_override: str | None = None
    if isinstance(contact_id_or_payload, dict):
        payload = contact_id_or_payload
        contact_id   = payload.get("contact_id", "")
        team_id      = payload.get("team_id", team_id)
        event_type   = payload.get("event_type", event_type)
        listing_id   = payload.get("listing_id")
        listing_address = payload.get("listing_address")
        preferred_time  = payload.get("preferred_time")
        contact_email   = payload.get("email")
        contact_name    = payload.get("name")
        nurture_goal_override = payload.get("nurture_goal_override")
    else:
        contact_id = str(contact_id_or_payload)

    team_uuid    = UUID(team_id)
    contact_uuid = UUID(contact_id)
    log = logger.bind(job="qualify_new_lead", contact_id=contact_id, event_type=event_type)
    log.info("start")

    async for session in get_tenant_db(team_uuid):
        user_id = await _get_system_user(session, team_uuid)
        contact = (await session.execute(
            select(Contact).where(
                Contact.id == contact_uuid,
                Contact.team_id == team_uuid,
                Contact.deleted_at.is_(None),
            )
        )).scalar_one_or_none()

        if not contact:
            log.warning("contact_not_found")
            return

        identifier = contact.email or f"{contact.first_name} {contact.last_name}".strip()
        email_to = contact.email or contact_email or ""

        # ── Tour confirmation email ────────────────────────────────────────────
        # schedule_tour job handles the calendar invite; this just sends the receipt.
        if event_type == "tour_request" and email_to:
            await _send_tour_confirmation(
                to_email=email_to,
                to_name=contact_name or f"{contact.first_name} {contact.last_name}".strip(),
                listing_address=listing_address or contact.property_label or "the property",
                preferred_time=preferred_time,
                log=log,
                team_id=team_uuid,
            )

        # ── Qualify via agent ──────────────────────────────────────────────────
        result = await _run_agent(
            team_uuid, user_id,
            goal=f"qualify lead: {identifier} (source: {event_type})",
            context={
                "agent_hint": "lead_qualifier",
                "contact": identifier,
                "contact_id": str(contact.id),
                "event_type": event_type,
                **({"listing_id": listing_id} if listing_id else {}),
            },
            log=log,
        )
        if result.get("_rate_limited"):
            log.warning("rate_limited_skipped")
        else:
            log.info("qualified", contact=identifier)

        # ── Nurturer: warm follow-up for saved/viewed and property_match ────────
        # Tour requests are handled by the `schedule_tour` job fired directly from
        # ingest_lead — no scheduler trigger needed here.
        if (event_type in ("saved_property", "multiple_views", "property_match") or nurture_goal_override) and email_to:
            property_ref = listing_address or contact.property_label or "the property"
            nurture_goal = nurture_goal_override or (
                f"Draft a warm follow-up for {identifier} who {event_type.replace('_', ' ')} "
                f"at {property_ref}. Reference the property and offer to answer questions."
            )
            try:
                nurture_result = await _run_agent(
                    team_uuid, user_id,
                    goal=nurture_goal,
                    context={
                        "agent_hint": "nurturer",
                        "contact": identifier,
                        "contact_id": str(contact.id),
                        "contact_email": email_to,
                        "contact_name": contact_name or f"{contact.first_name} {contact.last_name}".strip(),
                        "event_type": event_type,
                        "property_label": property_ref,
                        **({"listing_id": listing_id} if listing_id else {}),
                    },
                    log=log,
                )
                if nurture_result.get("_rate_limited"):
                    log.warning("nurture_rate_limited")
                else:
                    log.info("nurture_drafted", contact=identifier)
            except Exception as exc:
                log.warning("nurture_failed", error=str(exc))
        break


async def _send_tour_confirmation(
    to_email: str,
    to_name: str,
    listing_address: str,
    preferred_time: "str | None",
    log: "structlog.BoundLogger",
    team_id: "UUID | None" = None,
    is_virtual: bool = False,
) -> None:
    """Send a tour booking confirmation email."""
    import uuid as _uuid
    time_display = preferred_time or "your preferred time"
    tour_kind = "Virtual Tour" if is_virtual else "In-Person Tour"
    subject = f"{tour_kind} Request Received — {listing_address}"
    location_line = (
        "<p style=\"color:#475569\">📹 A video call link will be shared in your calendar invite.</p>"
        if is_virtual else
        f"<p style=\"color:#475569\">📍 {listing_address}</p>"
    )
    body_html = f"""
    <div style="font-family:sans-serif;max-width:560px;margin:0 auto;padding:32px 0">
      <h2 style="color:#1E305C;margin-bottom:8px">Tour Request Received</h2>
      <p style="color:#475569">Hi {to_name},</p>
      <p style="color:#475569">
        We received your {'virtual' if is_virtual else 'in-person'} tour request for
        <strong>{listing_address}</strong>.
        Your preferred time is <strong>{time_display}</strong>.
      </p>
      <div style="background:#f8f6f2;border-left:4px solid #A68B5B;padding:16px 20px;margin:20px 0;border-radius:0 8px 8px 0">
        <p style="margin:0;font-size:14px;color:#1E305C;font-weight:600">Tour Details</p>
        {location_line}
        <p style="margin:4px 0 0;font-size:14px;color:#475569">🕐 Preferred: {time_display}</p>
      </div>
      <p style="color:#475569">
        An Acufy agent will send you a calendar invite shortly to confirm your slot.
      </p>
      <p style="color:#94a3b8;font-size:12px;margin-top:32px">
        Acufy Homes · Real Estate Intelligence<br>
        <a href="http://localhost:5173" style="color:#A68B5B">acufy.homes</a>
      </p>
    </div>
    """
    body_text = (
        f"Hi {to_name},\n\n"
        f"We received your {'virtual' if is_virtual else 'in-person'} tour request "
        f"for {listing_address}. Preferred time: {time_display}.\n"
        "An Acufy agent will send you a calendar invite to confirm your slot.\n\n"
        "— Acufy Homes"
    )
    try:
        from app.providers.factory import get_email_provider
        from app.core.config import settings as _settings
        _tid = team_id or UUID(_settings.default_tenant_id)
        provider = get_email_provider()
        await provider.send_email(
            to=to_email,
            subject=subject,
            body_html=body_html,
            body_text=body_text,
            team_id=_tid,
            idempotency_key=f"tour-confirm-{to_email}-{str(_uuid.uuid4())[:8]}",
        )
        log.info("tour_confirmation_sent", to=to_email, virtual=is_virtual)
    except Exception as exc:
        log.warning("tour_confirmation_failed", error=str(exc))


# ── Main job ───────────────────────────────────────────────────────────────────

async def pipeline_sweep(ctx: dict, team_id: str = DEFAULT_TEAM_ID) -> None:
    """Full automated pipeline sweep. Enqueued as a cron job every 30 min."""
    from sqlalchemy import select
    from app.core.db import get_tenant_db
    from app.models.contact import Contact, ContactStage
    from app.models.deal import Deal, DealStage
    from app.models.account import Account
    from app.models.agent import AgentApproval, ApprovalActionType, ApprovalStatus

    team_uuid = UUID(team_id)
    log = logger.bind(job="pipeline_sweep", team_id=team_id)
    log.info("start")

    now = datetime.now(UTC)
    rescan_cutoff = now - timedelta(days=RESCAN_DAYS)

    async for session in get_tenant_db(team_uuid):
        user_id = await _get_system_user(session, team_uuid)

        # ── Stage 0: Auto-sync MLS listings → deals pipeline ────────────────
        log.info("stage_mls_sync")
        try:
            from app.routers.properties import run_mls_sync
            sync_result = await run_mls_sync(session, team_uuid, user_id)
            log.info("mls_sync.done", **{k: v for k, v in sync_result.items() if k != "message"})
        except Exception as exc:
            log.warning("mls_sync.failed", error=str(exc))

        # ── Stage 1: Qualify unscored leads ─────────────────────────────────
        unscored = (await session.execute(
            select(Contact).where(
                Contact.team_id == team_uuid,
                Contact.deleted_at.is_(None),
                Contact.stage == ContactStage.lead,
            ).where(
                (Contact.lead_score == 0) | Contact.lead_score.is_(None)
            ).limit(MAX_PER_STAGE)
        )).scalars().all()

        log.info("stage_qualify", count=len(unscored))
        for contact in unscored:
            identifier = contact.email or f"{contact.first_name} {contact.last_name}"
            result = await _run_agent(
                team_uuid, user_id,
                goal=f"qualify lead: {identifier}",
                context={
                    "agent_hint": "lead_qualifier",
                    "contact": identifier,
                    "contact_id": str(contact.id),
                },
                log=log,
            )
            if result.get("_rate_limited"):
                break

        # ── Stage 2: Research new prospects ─────────────────────────────────
        prospects = (await session.execute(
            select(Contact).where(
                Contact.team_id == team_uuid,
                Contact.deleted_at.is_(None),
                Contact.stage == ContactStage.prospect,
            ).limit(MAX_PER_STAGE)
        )).scalars().all()

        log.info("stage_research", total_prospects=len(prospects))
        for contact in prospects:
            cf = contact.custom_fields or {}
            last_research = _ts(cf, "pipeline_researched_at")
            if last_research and last_research > rescan_cutoff:
                continue

            account_name = ""
            if contact.account_id:
                acct = (await session.execute(
                    select(Account).where(Account.id == contact.account_id)
                )).scalar_one_or_none()
                if acct:
                    account_name = acct.name

            contact_name = f"{contact.first_name} {contact.last_name}".strip()
            await _run_agent(
                team_uuid, user_id,
                goal=f"research prospect: {contact_name}",
                context={
                    "agent_hint": "researcher",
                    "contact_id": str(contact.id),
                    "contact_name": contact_name,
                    "account_name": account_name,
                },
                log=log,
            )
            await _stamp(session, Contact, contact.id, team_uuid, "pipeline_researched_at", now)
            log.info("researched", contact=contact_name)

        # ── Stage 3: Nurture researched prospects ────────────────────────────
        log.info("stage_nurture")
        for contact in prospects:
            if not contact.email:
                continue
            cf = contact.custom_fields or {}
            if not _ts(cf, "pipeline_researched_at"):
                continue
            last_nurture = _ts(cf, "pipeline_nurtured_at")
            if last_nurture and last_nurture > rescan_cutoff:
                continue

            contact_name = f"{contact.first_name} {contact.last_name}".strip()
            await _run_agent(
                team_uuid, user_id,
                goal=f"nurture prospect: {contact_name}",
                context={
                    "agent_hint": "nurturer",
                    "contact_id": str(contact.id),
                    "contact_name": contact_name,
                    "contact_email": contact.email,
                    "contact_phone": contact.phone or "",
                    "consent_sms": bool(contact.consent_sms),
                    "segment": (
                        f"Send a warm follow-up to {contact_name} "
                        f"at {contact.email}. They are a qualified prospect."
                    ),
                },
                log=log,
            )
            await _stamp(session, Contact, contact.id, team_uuid, "pipeline_nurtured_at", now)
            log.info("nurtured", contact=contact_name)

        # ── Stage 4: Schedule meetings for nurtured prospects ────────────────
        log.info("stage_schedule")
        for contact in prospects:
            if not contact.email:
                continue
            cf = contact.custom_fields or {}
            if not _ts(cf, "pipeline_nurtured_at"):
                continue
            last_meeting = _ts(cf, "pipeline_meeting_at")
            if last_meeting and last_meeting > rescan_cutoff:
                continue

            contact_name = f"{contact.first_name} {contact.last_name}".strip()
            await _run_agent(
                team_uuid, user_id,
                goal=f"schedule meeting with prospect {contact_name}",
                context={
                    "agent_hint": "scheduler",
                    "contact_id": str(contact.id),
                    "contact_name": contact_name,
                    "contact_email": contact.email,
                    "attendees": [contact.email],
                    "duration_minutes": 30,
                    "meeting_title": f"Discovery Call — {contact_name}",
                },
                log=log,
            )
            await _stamp(session, Contact, contact.id, team_uuid, "pipeline_meeting_at", now)
            log.info("meeting_proposed", contact=contact_name)

        # ── Stage 5: Opportunity watch ────────────────────────────────────────
        log.info("stage_opportunity_watch")
        await _run_agent(
            team_uuid, user_id,
            goal=(
                "Monitor prospects from AcufyHomes: find tour requests without a scheduled meeting "
                "and saved/viewed properties without a nurture email, then flag them for follow-up."
            ),
            context={
                "agent_hint": "opportunity_watch",
                "days_threshold": 3,
            },
            log=log,
        )

        # ── Stage 6: Deal orchestration ───────────────────────────────────────
        active_deals = (await session.execute(
            select(Deal).join(DealStage, Deal.stage_id == DealStage.id).where(
                Deal.team_id == team_uuid,
                Deal.deleted_at.is_(None),
                DealStage.is_won.is_(False),
                DealStage.is_lost.is_(False),
            ).limit(MAX_PER_STAGE)
        )).scalars().all()

        log.info("stage_orchestrate", deals=len(active_deals))
        for deal in active_deals:
            cf = deal.custom_fields or {}
            last_orch = _ts(cf, "pipeline_orchestrated_at")
            if last_orch and last_orch > rescan_cutoff:
                continue
            await _run_agent(
                team_uuid, user_id,
                goal=f"orchestrate deal progression: {deal.name}",
                context={
                    "agent_hint": "deal_orchestrator",
                    "deal_id": str(deal.id),
                    "deal_name": deal.name,
                    "amount": float(deal.amount or 0),
                },
                log=log,
            )
            await _stamp(session, Deal, deal.id, team_uuid, "pipeline_orchestrated_at", now)

        # ── Stage 7: Proposal for deals in Proposal stage ────────────────────
        proposal_deals = (await session.execute(
            select(Deal).join(DealStage, Deal.stage_id == DealStage.id).where(
                Deal.team_id == team_uuid,
                Deal.deleted_at.is_(None),
                DealStage.name.ilike("%proposal%"),
            ).limit(MAX_PER_STAGE)
        )).scalars().all()

        log.info("stage_proposal", deals=len(proposal_deals))
        for deal in proposal_deals:
            cf = deal.custom_fields or {}
            last_prop = _ts(cf, "pipeline_proposal_at")
            if last_prop and last_prop > rescan_cutoff:
                continue
            await _run_agent(
                team_uuid, user_id,
                goal=f"generate proposal for deal: {deal.name}",
                context={
                    "agent_hint": "proposal",
                    "deal_id": str(deal.id),
                    "deal_name": deal.name,
                    "amount": float(deal.amount or 0),
                },
                log=log,
            )
            await _stamp(session, Deal, deal.id, team_uuid, "pipeline_proposal_at", now)

        # ── Stage 8: Auto-approve informational approvals ─────────────────────
        informational = [ApprovalActionType.research_insight, ApprovalActionType.flag_opportunity]
        pending_info = (await session.execute(
            select(AgentApproval).where(
                AgentApproval.team_id == team_uuid,
                AgentApproval.status == ApprovalStatus.pending,
                AgentApproval.action_type.in_(informational),
                AgentApproval.expires_at > now,
            )
        )).scalars().all()

        for approval in pending_info:
            approval.status = ApprovalStatus.approved
            approval.decided_at = now
        if pending_info:
            await session.commit()

        pool = await _arq_pool()
        for approval in pending_info:
            await pool.enqueue_job("send_approved_message", str(approval.id), team_id)
            log.info("auto_approved_info", action_type=approval.action_type.value, id=str(approval.id))
        await pool.aclose()

        # ── Stage 9: Auto-approve low-risk advance_deal ───────────────────────
        pending_advances = (await session.execute(
            select(AgentApproval).where(
                AgentApproval.team_id == team_uuid,
                AgentApproval.status == ApprovalStatus.pending,
                AgentApproval.action_type == ApprovalActionType.advance_deal,
                AgentApproval.expires_at > now,
            )
        )).scalars().all()

        low_risk = [
            a for a in pending_advances
            if (a.draft_content or {}).get("risk_level", "high") == "low"
        ]
        for approval in low_risk:
            approval.status = ApprovalStatus.approved
            approval.decided_at = now
        if low_risk:
            await session.commit()

        pool = await _arq_pool()
        for approval in low_risk:
            await pool.enqueue_job("send_approved_message", str(approval.id), team_id)
            log.info("auto_approved_advance", deal=(approval.draft_content or {}).get("deal_name"), id=str(approval.id))
        await pool.aclose()

        log.info("pipeline_sweep_complete", team_id=team_id)
        break
