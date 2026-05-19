import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.types import AgentState


async def scan_inactive_prospects(
    days_without_followup: int = 3,
    limit: int = 10,
    *,
    db: AsyncSession,
    team_id: UUID,
) -> list[dict[str, Any]]:
    """Scan prospects on AcufyHomes who need attention.

    Finds:
    - Tour-request contacts without a scheduled tour (no pipeline_meeting_at)
    - Saved/viewed-property contacts without recent nurture (no pipeline_nurtured_at)

    Args:
        days_without_followup: Flag contacts inactive for longer than this many days.
        limit: Maximum contacts to return.

    Returns:
        List of dicts with contact details, event type, property of interest, and days inactive.
    """
    cutoff = datetime.datetime.now(datetime.UTC) - datetime.timedelta(days=days_without_followup)

    stmt = text("""
        SELECT
            c.id,
            c.first_name || ' ' || c.last_name AS contact_name,
            c.email,
            c.phone,
            c.lead_source,
            c.property_label,
            c.stage,
            c.created_at,
            EXTRACT(DAY FROM NOW() - c.created_at)::int AS days_since_created,
            c.custom_fields->>'pipeline_meeting_at'    AS meeting_at,
            c.custom_fields->>'pipeline_nurtured_at'   AS nurtured_at
        FROM contacts c
        WHERE c.team_id = :team_id
          AND c.deleted_at IS NULL
          AND c.lead_source IN ('tour_request', 'saved_property', 'multiple_views')
          AND c.created_at < :cutoff
          AND (
              -- Tour requested but no meeting scheduled yet
              (c.lead_source = 'tour_request'
               AND (c.custom_fields->>'pipeline_meeting_at') IS NULL)
              OR
              -- Saved/viewed but no nurture ever sent
              (c.lead_source IN ('saved_property', 'multiple_views')
               AND (c.custom_fields->>'pipeline_nurtured_at') IS NULL)
          )
        ORDER BY c.created_at ASC
        LIMIT :limit
    """)

    result = await db.execute(stmt, {
        "team_id": str(team_id),
        "cutoff": cutoff,
        "limit": limit,
    })
    rows = result.all()

    if not rows:
        return [
            {
                "contact_id": "mock-contact-001",
                "contact_name": "Demo Prospect",
                "email": "demo@example.com",
                "phone": "",
                "lead_source": "tour_request",
                "property_label": "123 Oak Street, Chicago, IL",
                "stage": "lead",
                "days_since_created": days_without_followup + 1,
                "issue": "Tour requested but no meeting scheduled",
                "risk_hint": (
                    f"Prospect requested a tour {days_without_followup + 1} days ago "
                    "but no calendar slot has been proposed."
                ),
            }
        ]

    records = []
    for row in rows:
        days = int(row.days_since_created or 0)
        source = row.lead_source or "unknown"
        if source == "tour_request":
            issue = f"Tour requested {days} days ago — no meeting scheduled yet"
        else:
            issue = f"Property {source.replace('_', ' ')} {days} days ago — no follow-up sent"

        records.append({
            "contact_id": str(row.id),
            "contact_name": row.contact_name or "",
            "email": row.email or "",
            "phone": row.phone or "",
            "lead_source": source,
            "property_label": row.property_label or "unknown property",
            "stage": row.stage,
            "days_since_created": days,
            "issue": issue,
            "risk_hint": issue,
        })
    return records


async def flag_inactive_prospect(
    contact_id: str,
    contact_name: str,
    email: str,
    property_label: str,
    lead_source: str,
    days_inactive: int,
    risk_level: str,
    issue: str,
    recommended_action: str,
    *,
    db: AsyncSession,
    state: AgentState,
) -> dict[str, Any]:
    """Flag an inactive prospect for human follow-up.

    Args:
        contact_id: UUID string of the contact (or 'mock-contact-001' for demo).
        contact_name: Full name of the prospect.
        email: Prospect email address.
        property_label: Property they expressed interest in.
        lead_source: Original event type (tour_request, saved_property, multiple_views).
        days_inactive: Days since the original interaction with no follow-up.
        risk_level: Severity — 'low', 'medium', or 'high'.
        issue: Description of why this prospect needs attention.
        recommended_action: What the agent should do next.

    Returns:
        Dict with approval_id for tracking.
    """
    from app.models.agent import AgentApproval, ApprovalActionType, ApprovalStatus

    approval = AgentApproval(
        team_id=state.team_id,
        run_id=state.run_id,
        agent_name=state.current_agent or "opportunity_watch",
        action_type=ApprovalActionType.flag_opportunity,
        draft_content={
            "contact_id": contact_id,
            "contact_name": contact_name,
            "email": email,
            "property_label": property_label,
            "lead_source": lead_source,
            "days_inactive": days_inactive,
            "risk_level": risk_level,
            "issue": issue,
            "recommended_action": recommended_action,
        },
        agent_reasoning=(
            f"Prospect '{contact_name}' interested in '{property_label}' "
            f"has been inactive for {days_inactive} days. "
            f"Source: {lead_source}. Risk: {risk_level}. {issue}"
        )[:500],
        compliance_results={},
        status=ApprovalStatus.pending,
        expires_at=datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=3),
    )
    db.add(approval)
    await db.flush()
    from app.events.approval_events import push_approval_created
    push_approval_created(
        state.team_id, approval.id, approval.agent_name,
        "flag_opportunity", approval.draft_content,
    )

    return {
        "status": "flagged_for_review",
        "contact_name": contact_name,
        "property_label": property_label,
        "risk_level": risk_level,
        "approval_id": str(approval.id),
        "message": (
            f"Prospect '{contact_name}' flagged as {risk_level}-risk "
            f"({days_inactive} days inactive). Sent to Approvals queue."
        ),
    }
