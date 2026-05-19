"""Deals router."""
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Query
from fastapi import status as http_status

from app.core.auth.dependencies import AuthUser, ManagerUser, TenantDB
from app.schemas.common import Page
from app.schemas.deals import (
    ChecklistItemOut,
    ChecklistItemPatch,
    DealContactAdd,
    DealContactRoleOut,
    DealContactRoleUpdate,
    DealCreate,
    DealLostRequest,
    DealOut,
    DealStageOut,
    DealStageTransition,
    DealUpdate,
    LineItemCreate,
    LineItemOut,
    LineItemUpdate,
)
from app.services import deals as svc

router = APIRouter(prefix="/deals", tags=["Deals"])


@router.get("/stages", response_model=list[DealStageOut])
async def list_stages(db: TenantDB, user: AuthUser):
    from sqlalchemy import select
    from app.models.deal import DealStage
    result = await db.execute(select(DealStage).where(DealStage.team_id == user.team_id).order_by(DealStage.position))
    return result.scalars().all()


@router.get("", response_model=Page[DealOut])
async def list_deals(
    db: TenantDB,
    user: AuthUser,
    cursor: str | None = Query(None),
    limit: int = Query(50),
    sort_by: str = Query("created_at"),
    sort_dir: str = Query("desc"),
    stage_id: UUID | None = Query(None),
    owner_user_id: UUID | None = Query(None),
    account_id: UUID | None = Query(None),
    contact_id: UUID | None = Query(None),
    amount_min: Decimal | None = Query(None),
    amount_max: Decimal | None = Query(None),
):
    result = await svc.list_deals(
        db, user.team_id,
        cursor=cursor, limit=limit, sort_by=sort_by, sort_dir=sort_dir,
        stage_id=stage_id, owner_user_id=owner_user_id,
        account_id=account_id, contact_id=contact_id,
        amount_min=amount_min, amount_max=amount_max,
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.post("", response_model=DealOut, status_code=http_status.HTTP_201_CREATED)
async def create_deal(body: DealCreate, db: TenantDB, user: AuthUser):
    return await svc.create_deal(db, user.team_id, user.user_id, body)


@router.get("/{deal_id}", response_model=DealOut)
async def get_deal(deal_id: UUID, db: TenantDB, user: AuthUser):
    return await svc.get_deal(db, user.team_id, deal_id)


@router.put("/{deal_id}", response_model=DealOut)
async def update_deal(deal_id: UUID, body: DealUpdate, db: TenantDB, user: AuthUser):
    return await svc.update_deal(db, user.team_id, user.user_id, deal_id, body)


@router.patch("/{deal_id}", response_model=DealOut)
async def patch_deal(deal_id: UUID, body: DealUpdate, db: TenantDB, user: AuthUser):
    """PATCH alias for update_deal — accepts partial updates (same schema, all fields optional)."""
    return await svc.update_deal(db, user.team_id, user.user_id, deal_id, body)


@router.delete("/{deal_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_deal(deal_id: UUID, db: TenantDB, user: ManagerUser):
    await svc.delete_deal(db, user.team_id, user.user_id, deal_id)


@router.put("/{deal_id}/stage", response_model=DealOut)
async def transition_stage(deal_id: UUID, body: DealStageTransition, db: TenantDB, user: AuthUser):
    return await svc.transition_stage(db, user.team_id, user.user_id, deal_id, body)


@router.post("/{deal_id}/won", response_model=DealOut)
async def mark_won(deal_id: UUID, db: TenantDB, user: AuthUser):
    return await svc.mark_won(db, user.team_id, user.user_id, deal_id)


@router.post("/{deal_id}/lost", response_model=DealOut)
async def mark_lost(deal_id: UUID, body: DealLostRequest, db: TenantDB, user: AuthUser):
    return await svc.mark_lost(db, user.team_id, user.user_id, deal_id, body)


# ── Stakeholders ──────────────────────────────────────────────────────────────

@router.post("/{deal_id}/contacts", response_model=DealContactRoleOut, status_code=http_status.HTTP_201_CREATED)
async def add_deal_contact(deal_id: UUID, body: DealContactAdd, db: TenantDB, user: AuthUser):
    return await svc.add_deal_contact(db, user.team_id, user.user_id, deal_id, body)


@router.delete("/{deal_id}/contacts/{contact_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def remove_deal_contact(deal_id: UUID, contact_id: UUID, db: TenantDB, user: AuthUser):
    await svc.remove_deal_contact(db, user.team_id, user.user_id, deal_id, contact_id)


@router.put("/{deal_id}/contacts/{contact_id}/role", response_model=DealContactRoleOut)
async def update_deal_contact_role(
    deal_id: UUID, contact_id: UUID, body: DealContactRoleUpdate, db: TenantDB, user: AuthUser,
):
    return await svc.update_deal_contact_role(db, user.team_id, user.user_id, deal_id, contact_id, body)


# ── Line items ────────────────────────────────────────────────────────────────

@router.get("/closing-soon", response_model=list[DealOut])
async def get_closing_soon(
    db: TenantDB,
    user: AuthUser,
    days: int = Query(default=14, le=90),
):
    """Return open deals whose closing_date falls within the next N days."""
    from datetime import date, timedelta
    from sqlalchemy import select, and_
    from app.models.deal import Deal, DealStage

    today = date.today()
    cutoff = today + timedelta(days=days)

    won_lost_ids_q = (
        select(DealStage.id)
        .where(
            DealStage.team_id == user.team_id,
            (DealStage.is_won == True) | (DealStage.is_lost == True),
        )
    )
    result = await db.execute(
        select(Deal)
        .where(
            Deal.team_id == user.team_id,
            Deal.deleted_at.is_(None),
            Deal.closing_date.isnot(None),
            Deal.closing_date >= today,
            Deal.closing_date <= cutoff,
            ~Deal.stage_id.in_(won_lost_ids_q),
        )
        .order_by(Deal.closing_date)
    )
    return result.scalars().all()


@router.get("/commission-summary")
async def get_commission_summary(db: TenantDB, user: AuthUser):
    """Return total GCI (won deals) and pipeline commission estimates."""
    from sqlalchemy import select, func
    from app.models.deal import Deal, DealStage

    won_ids_q = select(DealStage.id).where(
        DealStage.team_id == user.team_id, DealStage.is_won == True
    )
    result = await db.execute(
        select(func.sum(Deal.sale_price), func.count(Deal.id))
        .where(Deal.team_id == user.team_id, Deal.stage_id.in_(won_ids_q))
    )
    row = result.first()
    total_volume = float(row[0] or 0)
    count = int(row[1] or 0)
    default_rate = 0.03
    return {
        "total_volume": total_volume,
        "deals_closed": count,
        "estimated_gci": round(total_volume * default_rate, 2),
        "avg_commission_rate": default_rate,
    }


@router.post("/{deal_id}/line-items", response_model=LineItemOut, status_code=http_status.HTTP_201_CREATED)
async def add_line_item(deal_id: UUID, body: LineItemCreate, db: TenantDB, user: AuthUser):
    return await svc.add_line_item(db, user.team_id, user.user_id, deal_id, body)


@router.put("/{deal_id}/line-items/{item_id}", response_model=LineItemOut)
async def update_line_item(deal_id: UUID, item_id: UUID, body: LineItemUpdate, db: TenantDB, user: AuthUser):
    return await svc.update_line_item(db, user.team_id, deal_id, item_id, body)


@router.delete("/{deal_id}/line-items/{item_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_line_item(deal_id: UUID, item_id: UUID, db: TenantDB, user: AuthUser):
    await svc.delete_line_item(db, user.team_id, deal_id, item_id)


# ── Transaction checklist ─────────────────────────────────────────────────────

@router.get("/{deal_id}/checklist", response_model=list[ChecklistItemOut])
async def get_checklist(deal_id: UUID, db: TenantDB, user: AuthUser):
    """Return all checklist items for a deal, grouped by stage."""
    return await svc.get_checklist(db, user.team_id, deal_id)


@router.patch("/{deal_id}/checklist/{item_id}", response_model=ChecklistItemOut)
async def patch_checklist_item(
    deal_id: UUID, item_id: UUID, body: ChecklistItemPatch, db: TenantDB, user: AuthUser
):
    """Mark a checklist item complete/incomplete."""
    return await svc.patch_checklist_item(db, user.team_id, user.user_id, deal_id, item_id, body)


# ── Team leaderboard ──────────────────────────────────────────────────────────

@router.get("/leaderboard", response_model=list[dict])
async def get_leaderboard(
    db: TenantDB,
    user: AuthUser,
    limit: int = Query(default=10, le=50),
):
    """Agent performance leaderboard — deals closed, GCI, pipeline value."""
    return await svc.get_leaderboard(db, user.team_id, limit=limit)
