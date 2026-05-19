import datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.types import AgentState


async def draft_email(
    to: str,
    subject: str,
    body_html: str,
    body_text: str,
    contact_id: str | None = None,
    deal_id: str | None = None,
    *,
    db: AsyncSession,
    state: AgentState,
) -> dict[str, Any]:
    """Draft an outreach email for human review before sending.

    Args:
        to: Recipient email address.
        subject: Email subject line.
        body_html: HTML body of the email.
        body_text: Plain-text body of the email.
        contact_id: Optional UUID string of the related contact.
        deal_id: Optional UUID string of the related deal.

    Returns:
        Status dict with approval_id.
    """
    from app.models.agent import AgentApproval, ApprovalActionType, ApprovalStatus

    approval = AgentApproval(
        team_id=state.team_id,
        run_id=state.run_id,
        agent_name=state.current_agent or "nurturer",
        action_type=ApprovalActionType.send_email,
        draft_content={
            "to": to,
            "subject": subject,
            "body_html": body_html,
            "body_text": body_text,
            "contact_id": contact_id,
            "deal_id": deal_id,
        },
        agent_reasoning=f"Drafted outreach email to {to} about '{subject}'.",
        compliance_results={},
        status=ApprovalStatus.pending,
        expires_at=datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=24),
    )
    db.add(approval)
    await db.flush()
    from app.events.approval_events import push_approval_created
    push_approval_created(state.team_id, approval.id, approval.agent_name, "send_email", approval.draft_content)
    return {
        "status": "queued_for_approval",
        "message": f"Email draft for {to} sent to Approvals queue for review.",
        "approval_id": str(approval.id),
    }


async def draft_sms(
    to: str,
    body: str,
    contact_id: str | None = None,
    *,
    db: AsyncSession,
    state: AgentState,
) -> dict[str, Any]:
    """Draft an SMS for human review before sending.

    Args:
        to: Recipient phone number in E.164 format.
        body: SMS body text.
        contact_id: Optional UUID string of the related contact.

    Returns:
        Status dict with approval_id.
    """
    from app.models.agent import AgentApproval, ApprovalActionType, ApprovalStatus

    approval = AgentApproval(
        team_id=state.team_id,
        run_id=state.run_id,
        agent_name=state.current_agent or "nurturer",
        action_type=ApprovalActionType.send_sms,
        draft_content={
            "to": to,
            "body": body,
            "contact_id": contact_id,
        },
        agent_reasoning=f"Drafted SMS to {to}.",
        compliance_results={},
        status=ApprovalStatus.pending,
        expires_at=datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=24),
    )
    db.add(approval)
    await db.flush()
    from app.events.approval_events import push_approval_created
    push_approval_created(state.team_id, approval.id, approval.agent_name, "send_sms", approval.draft_content)
    return {
        "status": "queued_for_approval",
        "message": f"SMS draft for {to} sent to Approvals queue for review.",
        "approval_id": str(approval.id),
    }


async def draft_nurture(
    contact_name: str,
    email_to: str,
    email_subject: str,
    email_body_html: str,
    email_body_text: str,
    sms_to: str,
    sms_body: str,
    contact_id: str | None = None,
    *,
    db: AsyncSession,
    state: AgentState,
) -> dict[str, Any]:
    """Draft both an email AND an SMS for a contact in one approval.

    The reviewer will choose which channel to actually send.

    Args:
        contact_name: Full name of the contact.
        email_to: Recipient email address (exact, no invention).
        email_subject: Email subject line.
        email_body_html: HTML body (must include unsubscribe link).
        email_body_text: Plain-text version of the email body.
        sms_to: Recipient phone in E.164 format (exact, no invention).
        sms_body: SMS text (max 160 chars).
        contact_id: Optional UUID string of the related contact.

    Returns:
        Status dict with approval_id.
    """
    from app.models.agent import AgentApproval, ApprovalActionType, ApprovalStatus

    approval = AgentApproval(
        team_id=state.team_id,
        run_id=state.run_id,
        agent_name=state.current_agent or "nurturer",
        action_type=ApprovalActionType.send_nurture,
        draft_content={
            "contact_name": contact_name,
            "contact_id": contact_id,
            "email": {
                "to": email_to,
                "subject": email_subject,
                "body_html": email_body_html,
                "body_text": email_body_text,
            },
            "sms": {
                "to": sms_to,
                "body": sms_body,
            },
            "selected_channel": "email",
        },
        agent_reasoning=(
            f"Drafted both email and SMS for {contact_name}. "
            "Reviewer will choose which channel to send."
        ),
        compliance_results={},
        status=ApprovalStatus.pending,
        expires_at=datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=24),
    )
    db.add(approval)
    await db.flush()
    from app.events.approval_events import push_approval_created
    push_approval_created(state.team_id, approval.id, approval.agent_name, "send_nurture", approval.draft_content)
    return {
        "status": "queued_for_approval",
        "message": (
            f"Dual-channel draft for {contact_name} sent to Approvals queue. "
            "Reviewer will choose email or SMS."
        ),
        "approval_id": str(approval.id),
    }
