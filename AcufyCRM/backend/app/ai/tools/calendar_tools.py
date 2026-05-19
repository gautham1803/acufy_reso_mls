"""Calendar tools — propose property tour time slots with editable invite draft."""
from __future__ import annotations

import datetime
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.types import AgentState

# Tour windows: (hour, minute, label)
_TOUR_WINDOWS = [
    (9, 0, "Morning"),
    (11, 0, "Late Morning"),
    (14, 0, "Afternoon"),
    (16, 0, "Late Afternoon"),
]


def _generate_slots(
    start_from: datetime.datetime,
    count: int,
    duration_minutes: int,
) -> list[dict]:
    """Generate `count` weekday tour slots spread across upcoming days."""
    slots: list[dict] = []
    candidate = start_from.replace(second=0, microsecond=0) + datetime.timedelta(days=1)
    days_checked = 0
    window_idx = 0

    while len(slots) < count and days_checked < 21:
        if candidate.weekday() < 5:  # Mon–Fri only
            hour, minute, label = _TOUR_WINDOWS[window_idx % len(_TOUR_WINDOWS)]
            slot_start = candidate.replace(hour=hour, minute=minute)
            slot_end = slot_start + datetime.timedelta(minutes=duration_minutes)
            slots.append({
                "slot_id": len(slots) + 1,
                "label": f"{label} — {slot_start.strftime('%A, %b %-d at %-I:%M %p')} UTC",
                "start": slot_start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "end": slot_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "duration_minutes": duration_minutes,
            })
            window_idx += 1
        candidate += datetime.timedelta(days=1)
        days_checked += 1

    return slots


async def propose_times(
    emails: str,
    duration_minutes: int,
    title: str = "Property Tour",
    property_address: str = "",
    location: str = "",
    notes: str = "",
    slot_count: int = 4,
    *,
    db: AsyncSession,
    state: AgentState,
) -> dict:
    """Propose available property tour time slots and queue an editable meeting invite for approval.

    Args:
        emails: Attendee email address(es), comma-separated if multiple.
        duration_minutes: Tour duration in minutes (integer).
        title: Meeting title (pre-filled with property address if not set).
        property_address: Property street address to show in title and location.
        location: Meeting/tour location (defaults to property_address).
        notes: Additional notes or instructions for the invite (editable before approving).
        slot_count: Number of selectable time slot options to generate (2–5).

    Returns:
        Dict with proposed slots, editable invite draft, and approval_id.
    """
    from app.models.agent import AgentApproval, ApprovalActionType, ApprovalStatus

    # Normalise types — Groq may pass strings for numeric params
    try:
        duration_minutes = int(duration_minutes)
    except (TypeError, ValueError):
        duration_minutes = 60
    try:
        slot_count = int(slot_count)
    except (TypeError, ValueError):
        slot_count = 4

    # Normalise emails — accept comma-separated string or already a list
    if isinstance(emails, list):
        email_list = [e.strip() for e in emails if e.strip()]
    else:
        email_list = [e.strip() for e in str(emails).split(",") if e.strip()]

    today = datetime.datetime.now(datetime.UTC)
    slots = _generate_slots(today, max(2, min(slot_count, 5)), duration_minutes)

    effective_title = title if title and title != "Property Tour" else (
        f"Property Tour — {property_address}" if property_address else "Property Tour"
    )
    effective_location = location or property_address or "To be confirmed"
    effective_notes = notes or (
        f"Tour of {property_address}." if property_address else "Property tour — details to follow."
    )

    approval = AgentApproval(
        team_id=state.team_id,
        run_id=state.run_id,
        agent_name=state.current_agent or "scheduler",
        action_type=ApprovalActionType.calendar_event,
        draft_content={
            # ── Editable invite fields ───────────────────────────────────────
            "title": effective_title,
            "location": effective_location,
            "description": effective_notes,
            "attendees": email_list,
            "duration_minutes": duration_minutes,
            # ── Selectable time slots ────────────────────────────────────────
            # Agent selects one slot_id before approving; UI renders as radio buttons
            "proposed_slots": slots,
            "selected_slot_id": None,  # set by reviewer before approving
        },
        agent_reasoning=(
            f"Proposed {len(slots)} tour time slot(s) for {', '.join(email_list)} "
            f"at {property_address or 'the property'} ({duration_minutes} min). "
            "Reviewer can select a slot and edit all invite fields before approving."
        ),
        compliance_results={},
        status=ApprovalStatus.pending,
        expires_at=today + datetime.timedelta(days=3),
    )
    db.add(approval)
    await db.flush()
    from app.events.approval_events import push_approval_created
    push_approval_created(state.team_id, approval.id, approval.agent_name, "calendar_event", approval.draft_content)

    return {
        "proposed_slots": slots,
        "invite_draft": {
            "title": effective_title,
            "location": effective_location,
            "description": effective_notes,
            "attendees": email_list,
        },
        "approval_id": str(approval.id),
        "message": (
            f"Tour proposal for {property_address or 'the property'} sent to Approvals queue. "
            f"{len(slots)} time slots available — select one and edit the invite before approving."
        ),
    }
