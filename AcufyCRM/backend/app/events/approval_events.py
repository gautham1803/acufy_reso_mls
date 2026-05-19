"""Fire-and-forget Redis pub/sub push when a new AgentApproval is created."""
from __future__ import annotations

import asyncio
import logging
from typing import Any
from uuid import UUID

logger = logging.getLogger(__name__)

_AGENT_LABELS: dict[str, str] = {
    "nurturer": "Nurturer Agent",
    "deal_orchestrator": "DealOrchestrator Agent",
    "scheduler": "Scheduler Agent",
    "compliance": "Compliance Agent",
    "lead_qualifier": "LeadQualifier Agent",
    "researcher": "Research Agent",
    "opportunity_watch": "OpportunityWatch Agent",
    "proposal": "Proposal Agent",
}


def _build_preview(action_type: str, draft_content: dict[str, Any]) -> str:
    d = draft_content or {}
    if action_type in ("send_email", "send_nurture"):
        email = d.get("email") or d
        return (email.get("subject", "") if isinstance(email, dict) else "")[:80]
    if action_type == "send_sms":
        return (d.get("body", "") or "")[:80]
    if action_type == "proposal_draft":
        sec = d.get("sections") or {}
        return (sec.get("header") or d.get("property_label") or d.get("deal_name") or "")[:80]
    if action_type == "calendar_event":
        return (d.get("title", "") or "")[:80]
    if action_type == "advance_deal":
        stage = d.get("recommended_stage", "")
        return f"→ {stage}"[:80]
    if action_type == "flag_opportunity":
        risk = (d.get("risk_level") or "").upper()
        name = d.get("deal_name", "")
        return f"{risk} risk: {name}"[:80]
    return ""


async def _push_async(team_id: UUID, payload: dict[str, Any]) -> None:
    try:
        from app.core.redis import get_redis_pool
        from app.events.bus import publish
        from app.events.types import APPROVAL_CREATED

        redis = await get_redis_pool()
        await publish(redis, APPROVAL_CREATED, payload, team_id=team_id)
    except Exception as exc:
        logger.debug("approval_events.push_failed: %s", exc)


def push_approval_created(
    team_id: UUID,
    approval_id: UUID,
    agent_name: str,
    action_type: str,
    draft_content: dict[str, Any],
) -> None:
    """Schedule a fire-and-forget Redis pub/sub push for a newly created approval."""
    d = draft_content or {}
    property_label = (
        d.get("property_label")
        or d.get("deal_name")
        or d.get("contact_name")
        or ""
    )
    preview = _build_preview(action_type, d)

    payload: dict[str, Any] = {
        "approval_id": str(approval_id),
        "agent_name": agent_name,
        "agent_label": _AGENT_LABELS.get(agent_name, agent_name),
        "action_type": action_type,
        "property_label": property_label,
        "preview": preview,
        "team_id": str(team_id),
    }

    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(_push_async(team_id, payload))
    except Exception:
        pass
