import uuid
from typing import Any
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

class ContactSummary(BaseModel):
    id: uuid.UUID
    name: str

class AccountSummary(BaseModel):
    id: uuid.UUID
    name: str

class DealSummary(BaseModel):
    id: uuid.UUID
    name: str
    stage_id: uuid.UUID

# Placeholder implementations, should query from db
async def search_contacts(
    query: str,
    *,
    db: AsyncSession,
    team_id: uuid.UUID,
):
    return []

async def get_contact(contact_id: uuid.UUID, *, db: AsyncSession, team_id: uuid.UUID):
    pass

async def check_consent(contact_id: uuid.UUID, channel: str, *, db: AsyncSession, team_id: uuid.UUID):
    return {"status": "granted"}


async def get_opportunity(opportunity_id: uuid.UUID, *, db: AsyncSession, team_id: uuid.UUID):
    return {"id": str(opportunity_id), "status": "open", "amount": 10000}
