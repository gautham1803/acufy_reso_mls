"""Agents API endpoints."""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.common import APIResponse

router = APIRouter(prefix="/api/v1/agents", tags=["agents"])


@router.get("/", response_model=APIResponse)
async def list_agents(
    city: Optional[str] = Query(None),
    specialisation: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Agent directory with filters."""
    return APIResponse(data=[])


@router.get("/{agent_id}", response_model=APIResponse)
async def get_agent(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Agent profile with stats and active listings."""
    return APIResponse(data={})


@router.get("/{agent_id}/listings", response_model=APIResponse)
async def get_agent_listings(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
):
    """All listings associated with this agent."""
    return APIResponse(data=[])


@router.post("/{agent_id}/contact")
async def contact_agent(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Send enquiry to agent."""
    return APIResponse(data={"status": "queued"})
