"""Deal service — full CRUD, stage transitions, stakeholders, line items, won/lost."""
from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

import structlog
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import write_audit
from app.core.pagination import PageResult, clamp_limit, encode_cursor
from app.models.deal import Deal, DealChecklistItem, DealContactAssociation, DealContactRole, DealLineItem, DealStage
from app.models.product import Product
from app.schemas.deals import (
    DealContactAdd,
    DealContactRoleUpdate,
    DealCreate,
    LineItemCreate,
    LineItemUpdate,
    DealLostRequest,
    DealStageTransition,
    DealUpdate,
)

logger: structlog.BoundLogger = structlog.get_logger(__name__)

# ── Transaction checklist templates (50 tasks across 9 RE pipeline stages) ───
_CHECKLIST: dict[str, list[tuple[str, int, bool]]] = {
    "Lead": [
        ("Verify contact info and preferred communication method", 1, True),
        ("Confirm budget range and buying timeline", 2, True),
    ],
    "Pre-Qualified": [
        ("Collect financial overview (income, savings, debt)", 1, True),
        ("Refer to lender or confirm pre-approval in progress", 2, True),
        ("Document must-have vs nice-to-have property features", 3, False),
        ("Set up MLS property search alerts for client", 4, False),
        ("Explain buyer agency agreement", 5, True),
    ],
    "Active Search": [
        ("Send first curated property match report", 1, True),
        ("Book first showing appointment", 2, True),
        ("Follow up within 24 h after each showing", 3, True),
        ("Narrow selection to top 2-3 properties with client", 4, False),
        ("Verify HOA fees and restrictions on shortlisted homes", 5, False),
        ("Confirm flood zone and insurance estimates", 6, False),
    ],
    "Offer Made": [
        ("Run comparative market analysis (CMA)", 1, True),
        ("Discuss offer strategy — price, terms, contingencies", 2, True),
        ("Draft purchase agreement with client", 3, True),
        ("Submit offer to listing agent", 4, True),
        ("Negotiate counter-offers", 5, False),
        ("Confirm earnest money amount and due date", 6, True),
        ("Attach pre-approval letter to offer", 7, True),
    ],
    "Under Contract": [
        ("Collect fully executed purchase agreement", 1, True),
        ("Submit earnest money deposit", 2, True),
        ("Order title search", 3, True),
        ("Notify lender — begin formal loan application", 4, True),
        ("Schedule home inspection within option period", 5, True),
        ("Review seller property disclosures", 6, True),
        ("Request HOA documents if applicable", 7, False),
        ("Set all contingency deadlines in calendar", 8, True),
    ],
    "Inspection": [
        ("Attend inspection or review report with client", 1, True),
        ("Negotiate repair credits or seller repairs", 2, False),
        ("Confirm repair resolution in writing", 3, True),
        ("Order termite/pest inspection if needed", 4, False),
        ("Review survey for encroachments", 5, False),
        ("Confirm homeowners insurance quote obtained", 6, True),
        ("Remove or waive inspection contingency in writing", 7, True),
    ],
    "Financing": [
        ("Confirm appraisal ordered by lender", 1, True),
        ("Review appraisal report with client", 2, True),
        ("Resolve appraisal gap if below purchase price", 3, False),
        ("Ensure all lender conditions and docs submitted", 4, True),
        ("Confirm formal loan approval — clear to close", 5, True),
        ("Review title commitment for issues", 6, True),
        ("Remove financing contingency in writing", 7, True),
    ],
    "Clear to Close": [
        ("Schedule final walkthrough 24-48 h before closing", 1, True),
        ("Confirm closing date, time, and location with all parties", 2, True),
        ("Review Closing Disclosure with client", 3, True),
        ("Verify wire instructions by phone — fraud prevention", 4, True),
        ("Remind buyer to bring cashier's check or confirm wire sent", 5, True),
        ("Confirm key and access handoff arrangements", 6, True),
    ],
    "Closed Won": [
        ("Attend closing and confirm all documents signed", 1, True),
        ("Confirm recording with title company", 2, True),
        ("Deliver keys and garage openers to buyer", 3, True),
        ("Send personalised thank-you note and request review", 4, True),
        ("File commission disbursement authorisation", 5, True),
    ],
}


def _calc_commission(deal: Deal) -> Decimal | None:
    """Return commission_amount from sale_price * commission_rate, or None."""
    price = deal.sale_price or deal.amount
    if price and deal.commission_rate:
        return (Decimal(str(price)) * Decimal(str(deal.commission_rate))).quantize(Decimal("0.01"))
    return None


async def _seed_checklist(
    session: AsyncSession, team_id: UUID, deal_id: UUID, stage_name: str
) -> None:
    """Insert checklist items for the given stage if not already present."""
    tasks = _CHECKLIST.get(stage_name, [])
    if not tasks:
        return
    # Skip if already seeded for this stage
    existing = (await session.execute(
        select(DealChecklistItem).where(
            DealChecklistItem.deal_id == deal_id,
            DealChecklistItem.stage_name == stage_name,
        ).limit(1)
    )).scalar_one_or_none()
    if existing:
        return
    for (task_name, order, required) in tasks:
        session.add(DealChecklistItem(
            team_id=team_id,
            deal_id=deal_id,
            stage_name=stage_name,
            task_name=task_name,
            task_order=order,
            is_required=required,
        ))


def _base_q(team_id: UUID):
    return select(Deal).where(Deal.team_id == team_id, Deal.deleted_at.is_(None))


async def list_deals(
    session: AsyncSession,
    team_id: UUID,
    *,
    cursor: str | None,
    limit: int,
    sort_by: str,
    sort_dir: str,
    stage_id: UUID | None,
    owner_user_id: UUID | None,
    account_id: UUID | None,
    contact_id: UUID | None,
    amount_min: Decimal | None,
    amount_max: Decimal | None,
) -> PageResult:
    from app.core.pagination import decode_cursor
    limit = clamp_limit(limit)
    col = getattr(Deal, sort_by, None) or Deal.created_at
    order = col.desc() if sort_dir == "desc" else col.asc()
    stmt = _base_q(team_id)
    if stage_id:
        stmt = stmt.where(Deal.stage_id == stage_id)
    if owner_user_id:
        stmt = stmt.where(Deal.owner_user_id == owner_user_id)
    if account_id:
        stmt = stmt.where(Deal.account_id == account_id)
    if contact_id:
        stmt = stmt.where(Deal.contact_id == contact_id)
    if amount_min is not None:
        stmt = stmt.where(Deal.amount >= amount_min)
    if amount_max is not None:
        stmt = stmt.where(Deal.amount <= amount_max)
    if cursor:
        sort_val, last_id = decode_cursor(cursor)
        from sqlalchemy import or_
        if sort_dir == "desc":
            stmt = stmt.where(or_(col < sort_val, (col == sort_val) & (Deal.id < last_id)))
        else:
            stmt = stmt.where(or_(col > sort_val, (col == sort_val) & (Deal.id > last_id)))
    stmt = stmt.order_by(order, Deal.id).limit(limit + 1)
    rows = (await session.execute(stmt)).scalars().all()
    has_more = len(rows) > limit
    page = list(rows[:limit])
    next_cursor = encode_cursor(getattr(page[-1], sort_by, page[-1].created_at), page[-1].id) if has_more and page else None
    return PageResult(items=page, next_cursor=next_cursor, has_more=has_more)


async def create_deal(session: AsyncSession, team_id: UUID, user_id: UUID, data: DealCreate) -> Deal:
    # Validate stage belongs to team
    stage = (await session.execute(
        select(DealStage).where(DealStage.id == data.stage_id, DealStage.team_id == team_id,
                                DealStage.deleted_at.is_(None))
    )).scalar_one_or_none()
    if not stage:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Stage not found in this team")

    # Ensure either contact_id or account_id is provided to satisfy DB constraint
    if not data.contact_id and not data.account_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            detail="Either contact_id or account_id must be provided")

    payload = data.model_dump()
    payload["owner_user_id"] = payload.get("owner_user_id") or user_id
    deal = Deal(team_id=team_id, **payload)
    deal.commission_amount = _calc_commission(deal)
    session.add(deal)
    await session.flush()
    # Seed initial checklist for the starting stage
    await _seed_checklist(session, team_id, deal.id, stage.name)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="deal",
                      entity_id=deal.id, action="create", new_value=data.model_dump(mode="json"))
    await session.commit()
    await session.refresh(deal)
    return deal


async def get_deal(session: AsyncSession, team_id: UUID, deal_id: UUID) -> Deal:
    d = (await session.execute(_base_q(team_id).where(Deal.id == deal_id))).scalar_one_or_none()
    if d is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Deal not found")
    return d


async def update_deal(session: AsyncSession, team_id: UUID, user_id: UUID,
                      deal_id: UUID, data: DealUpdate) -> Deal:
    deal = await get_deal(session, team_id, deal_id)
    if data.stage_id:
        stage = (await session.execute(
            select(DealStage).where(DealStage.id == data.stage_id, DealStage.team_id == team_id)
        )).scalar_one_or_none()
        if not stage:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Stage not found")
    old = {c.key: str(getattr(deal, c.key)) for c in deal.__table__.columns}
    updates = data.model_dump(exclude_unset=True)
    for f, v in updates.items():
        setattr(deal, f, v)
    # Recalculate commission whenever sale_price, amount, or commission_rate changes
    if any(k in updates for k in ("sale_price", "amount", "commission_rate")):
        deal.commission_amount = _calc_commission(deal)
    deal.updated_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="deal",
                      entity_id=deal.id, action="update", old_value=old,
                      new_value=data.model_dump(exclude_unset=True, mode="json"))
    await session.commit()
    await session.refresh(deal)
    return deal


async def delete_deal(session: AsyncSession, team_id: UUID, user_id: UUID, deal_id: UUID) -> None:
    deal = await get_deal(session, team_id, deal_id)
    deal.deleted_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="deal",
                      entity_id=deal.id, action="delete")
    await session.commit()


async def transition_stage(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    deal_id: UUID,
    data: DealStageTransition,
) -> Deal:
    deal = await get_deal(session, team_id, deal_id)
    stage = (await session.execute(
        select(DealStage).where(DealStage.id == data.stage_id, DealStage.team_id == team_id)
    )).scalar_one_or_none()
    if not stage:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Stage not found in this team")
    old_stage_id = deal.stage_id
    deal.stage_id = data.stage_id
    deal.updated_at = datetime.now(UTC)

    # Auto-generate checklist items for the new stage
    await _seed_checklist(session, team_id, deal.id, stage.name)

    # Recalculate commission when stage changes (sale_price may be set by now)
    deal.commission_amount = _calc_commission(deal)

    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="deal",
                      entity_id=deal.id, action="stage_change",
                      old_value={"stage_id": str(old_stage_id)},
                      new_value={"stage_id": str(data.stage_id), "stage_name": stage.name})
    await session.commit()
    await session.refresh(deal)
    return deal


async def mark_won(session: AsyncSession, team_id: UUID, user_id: UUID, deal_id: UUID) -> Deal:
    deal = await get_deal(session, team_id, deal_id)
    won_stage = (await session.execute(
        select(DealStage).where(DealStage.team_id == team_id, DealStage.is_won.is_(True),
                                DealStage.deleted_at.is_(None))
    )).scalar_one_or_none()
    if won_stage:
        deal.stage_id = won_stage.id
    deal.updated_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="deal",
                      entity_id=deal.id, action="won")
    await session.commit()
    await session.refresh(deal)
    return deal


async def mark_lost(
    session: AsyncSession, team_id: UUID, user_id: UUID, deal_id: UUID, data: DealLostRequest
) -> Deal:
    deal = await get_deal(session, team_id, deal_id)
    lost_stage = (await session.execute(
        select(DealStage).where(DealStage.team_id == team_id, DealStage.is_lost.is_(True),
                                DealStage.deleted_at.is_(None))
    )).scalar_one_or_none()
    if lost_stage:
        deal.stage_id = lost_stage.id
    deal.updated_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="deal",
                      entity_id=deal.id, action="lost",
                      new_value=data.model_dump(mode="json"))
    await session.commit()
    await session.refresh(deal)
    return deal


# ── Stakeholders (DealContactRole) ────────────────────────────────────────────

async def add_deal_contact(
    session: AsyncSession, team_id: UUID, user_id: UUID, deal_id: UUID, data: DealContactAdd
) -> DealContactAssociation:
    await get_deal(session, team_id, deal_id)
    existing = (await session.execute(
        select(DealContactAssociation).where(
            DealContactAssociation.deal_id == deal_id,
            DealContactAssociation.contact_id == data.contact_id,
            DealContactAssociation.deleted_at.is_(None),
        )
    )).scalar_one_or_none()
    if existing:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Contact already in deal")
    assoc = DealContactAssociation(
        team_id=team_id, deal_id=deal_id,
        contact_id=data.contact_id, role=data.role,
    )
    session.add(assoc)
    await session.flush()
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="deal_contact",
                      entity_id=assoc.id, action="add", new_value=data.model_dump(mode="json"))
    await session.commit()
    await session.refresh(assoc)
    return assoc


async def remove_deal_contact(
    session: AsyncSession, team_id: UUID, user_id: UUID, deal_id: UUID, contact_id: UUID
) -> None:
    assoc = (await session.execute(
        select(DealContactAssociation).where(
            DealContactAssociation.deal_id == deal_id,
            DealContactAssociation.contact_id == contact_id,
            DealContactAssociation.team_id == team_id,
            DealContactAssociation.deleted_at.is_(None),
        )
    )).scalar_one_or_none()
    if not assoc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Stakeholder not found")
    assoc.deleted_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="deal_contact",
                      entity_id=assoc.id, action="remove")
    await session.commit()


async def update_deal_contact_role(
    session: AsyncSession, team_id: UUID, user_id: UUID,
    deal_id: UUID, contact_id: UUID, data: DealContactRoleUpdate,
) -> DealContactAssociation:
    assoc = (await session.execute(
        select(DealContactAssociation).where(
            DealContactAssociation.deal_id == deal_id,
            DealContactAssociation.contact_id == contact_id,
            DealContactAssociation.team_id == team_id,
            DealContactAssociation.deleted_at.is_(None),
        )
    )).scalar_one_or_none()
    if not assoc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Stakeholder not found")
    assoc.role = data.role
    assoc.updated_at = datetime.now(UTC)
    await session.commit()
    await session.refresh(assoc)
    return assoc


# ── Line Items ────────────────────────────────────────────────────────────────

async def add_line_item(
    session: AsyncSession, team_id: UUID, user_id: UUID, deal_id: UUID, data: LineItemCreate
) -> DealLineItem:
    await get_deal(session, team_id, deal_id)
    product = (await session.execute(
        select(Product).where(Product.id == data.product_id, Product.team_id == team_id)
    )).scalar_one_or_none()
    if not product:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Product not found")
    total = data.quantity * data.unit_price * (1 - data.discount_pct / 100)
    item = DealLineItem(
        team_id=team_id, deal_id=deal_id,
        product_id=data.product_id, quantity=data.quantity,
        unit_price=data.unit_price, discount_pct=data.discount_pct, total=total,
    )
    session.add(item)
    await session.flush()
    await session.commit()
    await session.refresh(item)
    return item


async def update_line_item(
    session: AsyncSession, team_id: UUID, deal_id: UUID, item_id: UUID, data: LineItemUpdate
) -> DealLineItem:
    item = (await session.execute(
        select(DealLineItem).where(DealLineItem.id == item_id, DealLineItem.deal_id == deal_id,
                                   DealLineItem.team_id == team_id, DealLineItem.deleted_at.is_(None))
    )).scalar_one_or_none()
    if not item:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Line item not found")
    for f, v in data.model_dump(exclude_unset=True).items():
        setattr(item, f, v)
    item.total = item.quantity * item.unit_price * (1 - item.discount_pct / 100)
    item.updated_at = datetime.now(UTC)
    await session.commit()
    await session.refresh(item)
    return item


async def delete_line_item(
    session: AsyncSession, team_id: UUID, deal_id: UUID, item_id: UUID
) -> None:
    item = (await session.execute(
        select(DealLineItem).where(DealLineItem.id == item_id, DealLineItem.deal_id == deal_id,
                                   DealLineItem.team_id == team_id, DealLineItem.deleted_at.is_(None))
    )).scalar_one_or_none()
    if not item:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Line item not found")
    item.deleted_at = datetime.now(UTC)
    await session.commit()


# ── Checklist ─────────────────────────────────────────────────────────────────

async def get_checklist(
    session: AsyncSession, team_id: UUID, deal_id: UUID
) -> list[DealChecklistItem]:
    rows = (await session.execute(
        select(DealChecklistItem)
        .where(DealChecklistItem.deal_id == deal_id, DealChecklistItem.team_id == team_id)
        .order_by(DealChecklistItem.task_order)
    )).scalars().all()
    return list(rows)


async def patch_checklist_item(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    deal_id: UUID,
    item_id: UUID,
    data,
) -> DealChecklistItem:
    from app.schemas.deals import ChecklistItemPatch
    item = (await session.execute(
        select(DealChecklistItem).where(
            DealChecklistItem.id == item_id,
            DealChecklistItem.deal_id == deal_id,
            DealChecklistItem.team_id == team_id,
        )
    )).scalar_one_or_none()
    if not item:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Checklist item not found")
    if data.completed:
        item.completed_at = datetime.now(UTC)
        item.completed_by_id = user_id
    else:
        item.completed_at = None
        item.completed_by_id = None
    if data.notes is not None:
        item.notes = data.notes
    await session.commit()
    await session.refresh(item)
    return item


# ── Leaderboard ───────────────────────────────────────────────────────────────

async def get_leaderboard(
    session: AsyncSession, team_id: UUID, limit: int = 10
) -> list[dict]:
    from sqlalchemy import func, case
    from app.models.user import User

    # Won stage IDs for this team
    won_ids_q = select(DealStage.id).where(
        DealStage.team_id == team_id, DealStage.is_won.is_(True), DealStage.deleted_at.is_(None)
    ).scalar_subquery()

    rows = (await session.execute(
        select(
            User.id,
            User.full_name,
            User.email,
            func.count(Deal.id).label("total_deals"),
            func.sum(case((Deal.stage_id.in_(won_ids_q), 1), else_=0)).label("deals_closed"),
            func.sum(case((Deal.stage_id.in_(won_ids_q), Deal.commission_amount), else_=None)).label("total_gci"),
            func.sum(Deal.amount).label("pipeline_value"),
        )
        .join(Deal, (Deal.owner_user_id == User.id) & (Deal.team_id == team_id) & Deal.deleted_at.is_(None))
        .where(User.team_id == team_id, User.is_active.is_(True))
        .group_by(User.id, User.full_name, User.email)
        .order_by(func.sum(case((Deal.stage_id.in_(won_ids_q), Deal.commission_amount), else_=None)).desc().nulls_last())
        .limit(limit)
    )).all()

    return [
        {
            "user_id": str(r.id),
            "name": r.full_name or r.email,
            "total_deals": r.total_deals or 0,
            "deals_closed": int(r.deals_closed or 0),
            "total_gci": float(r.total_gci or 0),
            "pipeline_value": float(r.pipeline_value or 0),
        }
        for r in rows
    ]
