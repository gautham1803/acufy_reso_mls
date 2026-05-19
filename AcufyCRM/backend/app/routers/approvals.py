from __future__ import annotations

from datetime import datetime, timezone, timedelta
from typing import List
from uuid import UUID

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app.core.auth.dependencies import AuthUser, TenantDB
from app.models.agent import AgentApproval, ApprovalStatus
from app.schemas.approvals import ApprovalOut, ApprovalDecision

router = APIRouter(prefix="/approvals", tags=["Approvals"])


def _approval_out(r: AgentApproval) -> ApprovalOut:
    return ApprovalOut(
        id=r.id,
        run_id=r.run_id,
        agent_name=r.agent_name,
        action_type=r.action_type.value if hasattr(r.action_type, "value") else r.action_type,
        draft_content=r.draft_content,
        agent_reasoning=r.agent_reasoning,
        compliance_results=r.compliance_results,
        status=r.status.value if hasattr(r.status, "value") else r.status,
        decided_by=r.decided_by,
        decided_at=r.decided_at,
        expires_at=r.expires_at,
    )


@router.get("", response_model=List[ApprovalOut])
async def list_approvals(user: AuthUser, db: TenantDB):
    result = await db.execute(
        select(AgentApproval)
        .where(AgentApproval.team_id == user.team_id)
        .order_by(AgentApproval.expires_at.desc())
    )
    return [_approval_out(r) for r in result.scalars().all()]


@router.get("/pending", response_model=List[ApprovalOut])
async def list_pending_approvals(user: AuthUser, db: TenantDB):
    """Return only pending (not yet decided) approvals — polled by the UI."""
    result = await db.execute(
        select(AgentApproval)
        .where(
            AgentApproval.team_id == user.team_id,
            AgentApproval.status == ApprovalStatus.pending,
        )
        .order_by(AgentApproval.expires_at.asc())
    )
    return [_approval_out(r) for r in result.scalars().all()]


@router.post("/{approval_id}/decide", response_model=ApprovalOut)
async def decide_approval(
    approval_id: UUID,
    payload: ApprovalDecision,
    user: AuthUser,
    db: TenantDB,
):
    result = await db.execute(
        select(AgentApproval).where(
            AgentApproval.id == approval_id,
            AgentApproval.team_id == user.team_id,
        )
    )
    approval = result.scalar_one_or_none()
    if approval is None:
        raise HTTPException(status_code=404, detail="Approval not found")
    if approval.status != ApprovalStatus.pending:
        raise HTTPException(status_code=400, detail=f"Approval already {approval.status.value}")

    approval.status = ApprovalStatus.approved if payload.approved else ApprovalStatus.rejected
    approval.decided_by = user.user_id
    approval.decided_at = datetime.now(timezone.utc)

    # Merge reviewer edits into draft_content before the send worker runs
    base = dict(approval.draft_content or {})
    if payload.edited_content:
        # Deep-merge top-level keys; nested dicts (sections, email, sms) are merged one level
        for k, v in payload.edited_content.items():
            if isinstance(v, dict) and isinstance(base.get(k), dict):
                base[k] = {**base[k], **v}
            else:
                base[k] = v

    # For calendar events: resolve selected_slot_id → picked_slot for the send worker
    if (
        approval.action_type.value == "calendar_event"
        and payload.approved
        and payload.edited_content
    ):
        selected_slot_id = payload.edited_content.get("selected_slot_id")
        if selected_slot_id is not None:
            slots: list = base.get("proposed_slots", [])
            matched = next(
                (s for s in slots if isinstance(s, dict) and s.get("slot_id") == selected_slot_id),
                None,
            )
            if matched:
                base["picked_slot"] = matched.get("start")

    # For dual-channel nurture: honour selected_channel from payload or edited_content
    effective_channel = payload.selected_channel or (
        payload.edited_content.get("selected_channel") if payload.edited_content else None
    )
    if effective_channel and payload.approved:
        base["selected_channel"] = effective_channel

    approval.draft_content = base
    if payload.feedback:
        approval.human_edits = {"feedback": payload.feedback}

    db.add(approval)
    await db.commit()
    await db.refresh(approval)

    # Enqueue send job for approved messages
    if payload.approved:
        try:
            from app.workers.main import get_arq_pool
            pool = await get_arq_pool()
            await pool.enqueue_job(
                "send_approved_message",
                str(approval_id),
                str(user.team_id),
            )
        except Exception:
            # Non-fatal — admin can retry; log but don't fail the response
            import structlog
            structlog.get_logger(__name__).warning(
                "approvals.enqueue_failed", approval_id=str(approval_id)
            )

    return _approval_out(approval)


@router.post("/{approval_id}/revert", response_model=ApprovalOut)
async def revert_approval(
    approval_id: UUID,
    user: AuthUser,
    db: TenantDB,
):
    """Revert an approved or rejected approval back to pending so it can be re-decided."""
    result = await db.execute(
        select(AgentApproval).where(
            AgentApproval.id == approval_id,
            AgentApproval.team_id == user.team_id,
        )
    )
    approval = result.scalar_one_or_none()
    if approval is None:
        raise HTTPException(status_code=404, detail="Approval not found")
    if approval.status == ApprovalStatus.pending:
        raise HTTPException(status_code=400, detail="Approval is already pending")

    approval.status = ApprovalStatus.pending
    approval.decided_by = None
    approval.decided_at = None
    approval.human_edits = None
    # Extend expiry so the reverted item stays actionable
    approval.expires_at = datetime.now(timezone.utc) + timedelta(days=2)

    db.add(approval)
    await db.commit()
    await db.refresh(approval)
    return _approval_out(approval)
