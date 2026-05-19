"""Event type constants used across the event bus, workers, and WebSocket."""
from __future__ import annotations

# ── Lead / Contact ────────────────────────────────────────────────────────────
LEAD_CREATED = "lead.created"
LEAD_STAGE_CHANGED = "lead.stage_changed"
CONTACT_CREATED = "contact.created"
CONTACT_UPDATED = "contact.updated"

# ── Account ───────────────────────────────────────────────────────────────────
ACCOUNT_CREATED = "account.created"
ACCOUNT_UPDATED = "account.updated"
ACCOUNT_MERGED = "account.merged"

# ── Deal ──────────────────────────────────────────────────────────────────────
DEAL_CREATED = "deal.created"
DEAL_UPDATED = "deal.updated"
DEAL_STAGE_CHANGED = "deal.stage_changed"
DEAL_WON = "deal.won"
DEAL_LOST = "deal.lost"

# ── Messaging ─────────────────────────────────────────────────────────────────
MESSAGE_RECEIVED = "message.received"
MESSAGE_CONSENT_REVOKED = "message.consent_revoked"

# ── Calendar ──────────────────────────────────────────────────────────────────
CALENDAR_EVENT_CREATED = "calendar.event_created"

# ── Document ──────────────────────────────────────────────────────────────────
DOCUMENT_UPLOADED = "document.uploaded"

# ── Task ──────────────────────────────────────────────────────────────────────
TASK_OVERDUE = "task.overdue"

# ── Agent / Approval ──────────────────────────────────────────────────────────
APPROVAL_CREATED = "approval.created"
AGENT_STATUS = "agent.status"

# ── Notification (ephemeral) ──────────────────────────────────────────────────
NOTIFICATION = "notification"

# ── All event types for validation ────────────────────────────────────────────
ALL_EVENT_TYPES: frozenset[str] = frozenset({
    LEAD_CREATED, LEAD_STAGE_CHANGED,
    CONTACT_CREATED, CONTACT_UPDATED,
    ACCOUNT_CREATED, ACCOUNT_UPDATED, ACCOUNT_MERGED,
    DEAL_CREATED, DEAL_UPDATED, DEAL_STAGE_CHANGED, DEAL_WON, DEAL_LOST,
    MESSAGE_RECEIVED, MESSAGE_CONSENT_REVOKED,
    CALENDAR_EVENT_CREATED,
    DOCUMENT_UPLOADED,
    TASK_OVERDUE,
    APPROVAL_CREATED, AGENT_STATUS,
    NOTIFICATION,
})
