#!/usr/bin/env python3
"""Backfill deals for contacts with property_label but no associated deal.

Run from the backend directory:
    python scripts/backfill_deals.py
"""
import asyncio
import sys
from decimal import Decimal
from uuid import UUID

sys.path.insert(0, '/Users/vasavika_ravilla/Documents/real-estate-app/AcufyCRM/backend')

# Load env from both locations
from dotenv import load_dotenv
load_dotenv('/Users/vasavika_ravilla/Documents/real-estate-app/AcufyCRM/.env')
load_dotenv('/Users/vasavika_ravilla/Documents/real-estate-app/AcufyCRM/backend/.env')

from sqlalchemy import select
from app.core.config import settings
from app.core.db import get_tenant_db
from app.models.contact import Contact
from app.models.deal import Deal, DealStage
from app.models.user import User

_DEFAULT_TEAM_ID = UUID(settings.default_tenant_id)

_DEFAULT_STAGES = [
    ("Prospecting",   1,  10, False, False, "#94a3b8"),
    ("Qualification", 2,  25, False, False, "#3b82f6"),
    ("Proposal",      3,  50, False, False, "#f59e0b"),
    ("Negotiation",   4,  75, False, False, "#8b5cf6"),
    ("Closed Won",    5, 100, True,  False, "#10b981"),
    ("Closed Lost",   6,   0, False, True,  "#ef4444"),
]


async def backfill():
    team_id = _DEFAULT_TEAM_ID
    created_count = 0

    async for db in get_tenant_db(team_id):
        # Ensure stages exist
        stage_rows = (await db.execute(
            select(DealStage).where(DealStage.team_id == team_id, DealStage.deleted_at.is_(None))
        )).scalars().all()

        if not stage_rows:
            print("Seeding default deal stages...")
            for name, pos, prob, is_won, is_lost, color in _DEFAULT_STAGES:
                db.add(DealStage(
                    team_id=team_id, name=name, position=pos, probability=prob,
                    is_won=is_won, is_lost=is_lost, color=color,
                ))
            await db.flush()
            stage_rows = (await db.execute(
                select(DealStage).where(DealStage.team_id == team_id, DealStage.deleted_at.is_(None))
            )).scalars().all()

        stage_by_name = {s.name.lower(): s for s in stage_rows}
        prospecting = stage_by_name.get("prospecting") or stage_rows[0]

        sys_user_id = (await db.execute(
            select(User.id).where(User.team_id == team_id).limit(1)
        )).scalar_one_or_none()

        if not sys_user_id:
            print("ERROR: No system user found for team.")
            return

        # Get contacts with a property_label but no deal
        contacts = (await db.execute(
            select(Contact).where(
                Contact.team_id == team_id,
                Contact.property_label.isnot(None),
                Contact.property_label != "",
            )
        )).scalars().all()

        for contact in contacts:
            addr = contact.property_label
            existing_deal = (await db.execute(
                select(Deal).where(
                    Deal.team_id == team_id,
                    Deal.deleted_at.is_(None),
                    Deal.property_label.ilike(addr),
                )
            )).scalar_one_or_none()

            if existing_deal:
                print(f"  SKIP  {contact.email} — deal already exists: {addr}")
                continue

            deal = Deal(
                team_id=team_id,
                name=addr,
                stage_id=prospecting.id,
                contact_id=contact.id,
                account_id=contact.account_id,
                owner_user_id=sys_user_id,
                property_label=addr,
                probability=prospecting.probability,
            )
            db.add(deal)
            created_count += 1
            print(f"  CREATE deal for {contact.email} → {addr} [Prospecting]")

        await db.commit()

    print(f"\nDone. {created_count} deal(s) created.")


if __name__ == "__main__":
    asyncio.run(backfill())
