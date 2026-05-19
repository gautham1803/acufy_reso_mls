import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.ai.types import AgentState


async def _find_deal(db: AsyncSession, deal_id_or_name: str, team_id):
    """Look up a deal by UUID or partial name."""
    from app.models.deal import Deal

    # Try parsing as UUID first
    try:
        uid = UUID(deal_id_or_name)
        result = await db.execute(select(Deal).where(Deal.id == uid, Deal.team_id == team_id))
        deal = result.scalar_one_or_none()
        if deal:
            return deal
    except (ValueError, AttributeError):
        pass

    # Fallback: case-insensitive name search
    result = await db.execute(
        select(Deal).where(
            Deal.team_id == team_id,
            Deal.name.ilike(f"%{deal_id_or_name}%"),
        )
    )
    return result.scalars().first()


async def propose_deal_advance(
    deal_id: str,
    recommended_stage: str,
    reasoning: str,
    next_steps: str,
    *,
    db: AsyncSession,
    state: AgentState,
) -> dict:
    """Propose advancing a deal to the next stage and queue for human approval.

    Args:
        deal_id: UUID or name of the deal to advance.
        recommended_stage: Suggested next stage name (e.g. 'Proposal', 'Negotiation').
        reasoning: Why the deal should advance (based on similar deal analysis).
        next_steps: Concrete actions the rep should take.

    Returns:
        Dict with approval_id and deal info for tracking.
    """
    from app.models.agent import AgentApproval, ApprovalActionType, ApprovalStatus

    deal = await _find_deal(db, deal_id, state.team_id)
    if not deal:
        return {"status": "error", "message": f"Deal '{deal_id}' not found"}

    approval = AgentApproval(
        team_id=state.team_id,
        run_id=state.run_id,
        agent_name=state.current_agent or "deal_orchestrator",
        action_type=ApprovalActionType.advance_deal,
        draft_content={
            "deal_id": str(deal.id),
            "deal_name": deal.name,
            "current_stage_id": str(deal.stage_id),
            "recommended_stage": recommended_stage,
            "reasoning": reasoning,
            "next_steps": next_steps,
            "amount": str(deal.amount) if deal.amount else "TBD",
            "currency": deal.currency or "USD",
        },
        agent_reasoning=reasoning[:500],
        compliance_results={},
        status=ApprovalStatus.pending,
        expires_at=datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=3),
    )
    db.add(approval)
    await db.flush()
    from app.events.approval_events import push_approval_created
    push_approval_created(state.team_id, approval.id, approval.agent_name, "advance_deal", approval.draft_content)
    return {
        "status": "proposed",
        "deal_name": deal.name,
        "recommended_stage": recommended_stage,
        "approval_id": str(approval.id),
        "message": f"Deal advance proposal for '{deal.name}' → {recommended_stage} sent to Approvals queue.",
    }
