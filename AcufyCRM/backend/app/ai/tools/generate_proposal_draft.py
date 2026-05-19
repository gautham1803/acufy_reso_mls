"""Generate a real-estate purchase proposal draft and queue it for human review."""
from __future__ import annotations

import datetime
from decimal import Decimal, ROUND_HALF_UP
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.ai.types import AgentState


def _monthly_payment(principal: Decimal, annual_rate_pct: Decimal, term_years: int) -> Decimal:
    """Standard amortisation formula M = P·r(1+r)^n / ((1+r)^n − 1)."""
    if annual_rate_pct <= 0 or term_years <= 0 or principal <= 0:
        return Decimal("0.00")
    r = annual_rate_pct / Decimal("1200")  # monthly rate
    n = term_years * 12
    factor = (1 + r) ** n
    monthly = principal * (r * factor) / (factor - 1)
    return monthly.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


async def _find_deal(db: AsyncSession, deal_id_or_name: str, team_id):
    from app.models.deal import Deal

    try:
        uid = UUID(deal_id_or_name)
        result = await db.execute(select(Deal).where(Deal.id == uid, Deal.team_id == team_id))
        deal = result.scalar_one_or_none()
        if deal:
            return deal
    except (ValueError, AttributeError):
        pass

    result = await db.execute(
        select(Deal).where(
            Deal.team_id == team_id,
            Deal.name.ilike(f"%{deal_id_or_name}%"),
        )
    )
    return result.scalars().first()


async def generate_proposal(
    deal_id: str,
    context: str,
    offered_price: str = "",
    *,
    db: AsyncSession,
    state: AgentState,
) -> dict:
    """Generate a real-estate purchase proposal and queue it for agent review.

    Args:
        deal_id: UUID or name of the deal to generate a proposal for.
        context: Additional context or notes for the proposal (buyer situation, contingencies, etc.).
        offered_price: Buyer's offered purchase price (optional, defaults to deal sale_price or list_price).

    Returns:
        A dict with status and approval_id for tracking.
    """
    from app.models.agent import AgentApproval, ApprovalActionType, ApprovalStatus

    deal = await _find_deal(db, deal_id, state.team_id)
    if not deal:
        return {"status": "error", "message": f"Deal '{deal_id}' not found"}

    # Resolve offered price
    try:
        sale_price = Decimal(str(offered_price)) if offered_price else None
    except Exception:
        sale_price = None

    sale_price = sale_price or deal.sale_price or deal.amount or Decimal("0")
    list_price = deal.amount or sale_price
    currency = deal.currency or "USD"
    property_label = deal.property_label or deal.name

    # Mortgage fields
    mortgage_amount = deal.mortgage_amount or max(Decimal("0"), sale_price - Decimal("0"))
    mortgage_rate = deal.mortgage_rate or Decimal("6.75")
    mortgage_term_years = deal.mortgage_term_years or 30
    closing_costs = deal.closing_costs or (sale_price * Decimal("0.03")).quantize(Decimal("0.01"))
    closing_date = deal.closing_date

    # Monthly payment estimate
    monthly_est = _monthly_payment(mortgage_amount, mortgage_rate, mortgage_term_years)

    # Down payment
    down_payment = max(Decimal("0"), sale_price - mortgage_amount)

    closing_date_str = closing_date.isoformat() if closing_date else "To be negotiated"

    approval = AgentApproval(
        team_id=state.team_id,
        run_id=state.run_id,
        agent_name=state.current_agent or "proposal",
        action_type=ApprovalActionType.proposal_draft,
        draft_content={
            "deal_id": str(deal.id),
            "deal_name": deal.name,
            "property_label": property_label,
            "currency": currency,
            # Financials — all editable in Approvals UI before sending
            "list_price": str(list_price),
            "offered_price": str(sale_price),
            "down_payment": str(down_payment),
            "mortgage_amount": str(mortgage_amount),
            "mortgage_rate_pct": str(mortgage_rate),
            "mortgage_term_years": mortgage_term_years,
            "monthly_payment_estimate": str(monthly_est),
            "closing_costs": str(closing_costs),
            "closing_date": closing_date_str,
            # Proposal narrative sections — all editable
            "sections": {
                "header": f"Purchase Proposal — {property_label}",
                "offer_summary": (
                    f"We are pleased to present a purchase offer of {currency} {sale_price:,.2f} "
                    f"for the property at {property_label}."
                    + (
                        f" The listed price is {currency} {list_price:,.2f}."
                        if list_price != sale_price else ""
                    )
                ),
                "mortgage_breakdown": (
                    f"Proposed financing: {currency} {mortgage_amount:,.2f} loan at "
                    f"{mortgage_rate}% APR over {mortgage_term_years} years. "
                    f"Estimated monthly payment: {currency} {monthly_est:,.2f}. "
                    f"Down payment: {currency} {down_payment:,.2f}."
                ),
                "closing_details": (
                    f"Estimated closing costs: {currency} {closing_costs:,.2f}. "
                    f"Proposed closing date: {closing_date_str}."
                ),
                "contingencies": (
                    "This offer is contingent upon satisfactory home inspection, "
                    "appraisal at or above offered price, and mortgage financing approval."
                ),
                "additional_notes": context,
                "next_steps": (
                    "1. Seller reviews and responds to this offer.\n"
                    "2. Negotiate any counter-offer terms.\n"
                    "3. Execute Purchase and Sale Agreement.\n"
                    "4. Complete inspections and appraisal.\n"
                    "5. Final walkthrough and closing."
                ),
            },
            "generated_at": datetime.datetime.now(datetime.UTC).isoformat(),
        },
        agent_reasoning=(
            f"Generated purchase proposal for '{property_label}': "
            f"offered {currency} {sale_price:,.2f} (list {currency} {list_price:,.2f}), "
            f"mortgage {currency} {mortgage_amount:,.2f} @ {mortgage_rate}% / {mortgage_term_years}yr, "
            f"est. closing {closing_date_str}."
        ),
        compliance_results={},
        status=ApprovalStatus.pending,
        expires_at=datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=7),
    )
    db.add(approval)
    await db.flush()
    from app.events.approval_events import push_approval_created
    push_approval_created(state.team_id, approval.id, approval.agent_name, "proposal_draft", approval.draft_content)
    return {
        "status": "draft_created",
        "deal_name": deal.name,
        "property_label": property_label,
        "approval_id": str(approval.id),
        "message": (
            f"Purchase proposal for '{property_label}' sent to Approvals queue. "
            "All financial fields and narrative sections are editable before sending."
        ),
    }
