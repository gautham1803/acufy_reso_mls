"""Properties router — auto-sync MLS listings → CRM deals pipeline."""
from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

import structlog
from fastapi import APIRouter, status
from sqlalchemy import select, text

from app.core.auth.dependencies import AuthUser, TenantDB
from app.core.db import get_mls_db, get_tenant_db
from app.models.account import Account
from app.models.agent import AgentRun, AgentRunStatus
from app.models.deal import Deal, DealStage

logger: structlog.BoundLogger = structlog.get_logger(__name__)

router = APIRouter(prefix="/properties", tags=["Properties"])

# MLS status → CRM deal stage (seeded stage names)
MLS_STATUS_TO_STAGE: dict[str, str] = {
    "pending":     "Negotiation",
    "active":      "Proposal",
    "closed":      "Closed Won",
    "sold":        "Closed Won",
    "foreclosure": "Closed Lost",
    "reo":         "Closed Lost",
}

# Raw SQL: join property → contact_listings → member to get listing agent
# DISTINCT ON (p.id) ensures one row per property even when multiple contact_listings rows match
_MLS_QUERY = text("""
    SELECT DISTINCT ON (p.id)
        p.id                                                    AS listing_id,
        COALESCE(
            p.unparsed_address,
            CONCAT_WS(' ', p.street_number, p.street_name)
        )                                                       AS address,
        COALESCE(p.city, '')                                    AS city,
        COALESCE(p.state_or_province, '')                       AS state,
        COALESCE(p.list_price, 0)                               AS list_price,
        LOWER(COALESCE(p.standard_status, 'active'))            AS mls_status,
        COALESCE(p.property_sub_type, p.property_type, '')      AS property_type,
        m.member_full_name                                      AS agent_name,
        m.member_email                                          AS agent_email,
        COALESCE(p.bedrooms_total, 0)                           AS beds,
        COALESCE(p.bathrooms_total_integer, 0)                  AS baths,
        COALESCE(p.living_area, 0)                              AS sqft,
        med.media_url                                           AS photo_url
    FROM property p
    LEFT JOIN contact_listings cl
           ON cl.listing = p.id
          AND LOWER(cl.contact_listing_preference) LIKE '%listingagent%'
    LEFT JOIN member m ON m.id = cl.contact
    LEFT JOIN media med
           ON med.resource_record_key = p.listing_key
          AND med.preferred_photo_yn = true
    WHERE LOWER(COALESCE(p.standard_status, '')) IN
          ('active','pending','closed','sold','foreclosure','reo')
    ORDER BY p.id
    LIMIT 500
""")


async def _get_or_create_account(
    db: Any, team_id: UUID, user_id: UUID, agent_name: str | None
) -> UUID:
    """Return existing Account.id for agent_name, creating one if needed."""
    name = (agent_name or "MLS Listing Agent").strip() or "MLS Listing Agent"

    existing = (await db.execute(
        select(Account).where(Account.team_id == team_id, Account.name == name)
    )).scalar_one_or_none()

    if existing:
        return existing.id

    account = Account(
        team_id=team_id,
        name=name,
        industry="Real Estate",
        owner_user_id=user_id,
    )
    db.add(account)
    await db.flush()
    return account.id


async def run_mls_sync(db: Any, team_id: UUID, user_id: UUID) -> dict[str, Any]:
    """
    Core sync logic — reusable by HTTP endpoint and pipeline_sweep.

    Reads MLS database directly, joins listing agents, creates/updates:
      - Account per listing agent
      - Deal per property linked to that Account
    """
    # ── Load deal stages (auto-seed defaults if team has none) ───────────────
    stage_rows = (await db.execute(
        select(DealStage).where(DealStage.team_id == team_id, DealStage.deleted_at.is_(None))
    )).scalars().all()

    if not stage_rows:
        logger.info("mls_sync.seeding_stages", team_id=str(team_id))
        _default_stages = [
            ("Prospecting",  1,  10, False, False, "#94a3b8"),
            ("Qualification",2,  25, False, False, "#3b82f6"),
            ("Proposal",     3,  50, False, False, "#f59e0b"),
            ("Negotiation",  4,  75, False, False, "#8b5cf6"),
            ("Closed Won",   5, 100, True,  False, "#10b981"),
            ("Closed Lost",  6,   0, False, True,  "#ef4444"),
        ]
        for name, pos, prob, is_won, is_lost, color in _default_stages:
            db.add(DealStage(
                team_id=team_id,
                name=name,
                position=pos,
                probability=prob,
                is_won=is_won,
                is_lost=is_lost,
                color=color,
            ))
        await db.flush()
        stage_rows = (await db.execute(
            select(DealStage).where(DealStage.team_id == team_id, DealStage.deleted_at.is_(None))
        )).scalars().all()

    stage_by_name: dict[str, DealStage] = {s.name.lower(): s for s in stage_rows}

    def _stage(mls_status: str) -> DealStage | None:
        target = MLS_STATUS_TO_STAGE.get(mls_status, "Proposal")
        return stage_by_name.get(target.lower())

    # ── Query MLS DB ──────────────────────────────────────────────────────────
    try:
        async for mls_session in get_mls_db():
            rows = (await mls_session.execute(_MLS_QUERY)).mappings().all()
            break
    except Exception as exc:
        logger.error("mls_sync.db_error", error=str(exc))
        return {"synced": 0, "updated": 0, "skipped": 0, "error": str(exc)}

    if not rows:
        return {"synced": 0, "updated": 0, "skipped": 0, "message": "No MLS listings found"}

    # ── Cache existing deals by address key ───────────────────────────────────
    existing_deals: list[Deal] = (await db.execute(
        select(Deal).where(Deal.team_id == team_id, Deal.deleted_at.is_(None))
    )).scalars().all()
    existing_by_addr: dict[str, Deal] = {
        (d.property_label or "").lower().strip(): d
        for d in existing_deals
        if d.property_label
    }

    # ── Cache agent → Account id ──────────────────────────────────────────────
    agent_account_cache: dict[str, UUID] = {}

    synced = updated = skipped = 0

    for row in rows:
        mls_status: str = row["mls_status"]
        stage = _stage(mls_status)
        if not stage:
            skipped += 1
            continue

        address: str = (row["address"] or "").strip()
        city: str = row["city"]
        state: str = row["state"]
        price: int = int(row["list_price"] or 0)
        agent_name: str | None = row["agent_name"]

        full_address = ", ".join(p for p in [address, city, state] if p)
        addr_key = full_address.lower().strip()
        deal_name = f"{address or 'MLS Property'} — {city}"

        # Get or create Account for this listing agent
        agent_key = (agent_name or "").strip().lower() or "mls listing agent"
        if agent_key not in agent_account_cache:
            account_id = await _get_or_create_account(db, team_id, user_id, agent_name)
            agent_account_cache[agent_key] = account_id
        account_id = agent_account_cache[agent_key]

        listing_id: int = row["listing_id"]
        photo_url: str | None = row["photo_url"]
        beds: int = int(row["beds"] or 0)
        baths: int = int(row["baths"] or 0)
        sqft: int = int(row["sqft"] or 0)
        property_type: str = row["property_type"] or ""

        new_cf: dict = {
            "mls_listing_id": listing_id,
            "beds": beds,
            "baths": baths,
            "sqft": sqft,
            "property_type": property_type,
        }
        if photo_url:
            new_cf["photo_url"] = photo_url

        if addr_key in existing_by_addr:
            existing = existing_by_addr[addr_key]
            changed = False
            if existing.stage_id != stage.id:
                existing.stage_id = stage.id
                changed = True
            if price and existing.amount != Decimal(price):
                existing.amount = Decimal(price)
                changed = True
            if existing.account_id != account_id:
                existing.account_id = account_id
                changed = True
            existing_cf = existing.custom_fields or {}
            merged_cf = {**existing_cf, **new_cf}
            if merged_cf != existing_cf:
                existing.custom_fields = merged_cf
                changed = True
            if changed:
                updated += 1
            else:
                skipped += 1
            continue

        deal = Deal(
            team_id=team_id,
            name=deal_name,
            amount=Decimal(price) if price else None,
            stage_id=stage.id,
            account_id=account_id,
            owner_user_id=user_id,
            property_label=full_address,
            probability=stage.probability,
            custom_fields=new_cf,
        )
        db.add(deal)
        synced += 1
        existing_by_addr[addr_key] = deal

    await db.commit()

    completed_at = datetime.now(UTC)
    result_summary = {
        "synced": synced,
        "updated": updated,
        "skipped": skipped,
        "total_listings": len(rows),
        "message": f"Sync complete: {synced} new, {updated} updated, {skipped} unchanged.",
    }

    # ── Record sync as an AgentRun so it appears in the UI logs ──────────────
    try:
        run = AgentRun(
            team_id=team_id,
            user_id=user_id,
            goal=f"mls_sync: synced {synced} new deals, {updated} updated from {len(rows)} MLS listings",
            context={
                "agent_hint": "mls_sync",
                "synced": synced,
                "updated": updated,
                "skipped": skipped,
                "total_listings": len(rows),
            },
            status=AgentRunStatus.complete,
            started_at=completed_at,
            completed_at=completed_at,
            total_cost_usd=Decimal("0"),
        )
        db.add(run)
        await db.commit()
    except Exception as exc:
        logger.warning("mls_sync.run_log_failed", error=str(exc))

    logger.info("mls_sync.done", synced=synced, updated=updated, skipped=skipped)
    return result_summary


@router.post(
    "/sync-from-mls",
    status_code=status.HTTP_200_OK,
    summary="Auto-sync MLS listings into CRM deals pipeline",
)
async def sync_mls_to_deals(db: TenantDB, user: AuthUser) -> dict[str, Any]:
    return await run_mls_sync(db, user.team_id, user.user_id)
