from typing import Any
from uuid import UUID
from pydantic import BaseModel, Field

from app.ai.types import AgentState
from app.ai.memory import (
    MemoryService,
    MemoryChunkSummary,
    MemoryChunkWithScore,
    ContactSimilarityResult,
    DealSimilarityResult,
    ActivitySearchResult,
    ProductRecommendation
)

async def store_memory(
    content: str,
    contact_id: UUID | None = None,
    account_id: UUID | None = None,
    deal_id: UUID | None = None,
    metadata: dict[str, Any] | None = None,
    *,
    memory_service: MemoryService,
    state: AgentState
) -> MemoryChunkSummary:
    chunk = await memory_service.store(
        content=content,
        team_id=state.team_id,
        source_agent=state.current_agent or "unknown",
        contact_id=contact_id,
        account_id=account_id,
        deal_id=deal_id,
        metadata=metadata,
    )
    return MemoryChunkSummary(
        id=chunk.id,
        content_preview=chunk.content[:100],
        created_at=chunk.created_at
    )

async def retrieve_memory(
    query: str,
    limit: int = 10,
    contact_id: UUID | None = None,
    account_id: UUID | None = None,
    deal_id: UUID | None = None,
    min_similarity: float = 0.6,
    *,
    memory_service: MemoryService,
    state: AgentState
) -> list[MemoryChunkWithScore]:
    return await memory_service.retrieve(
        query=query,
        team_id=state.team_id,
        limit=limit,
        contact_id=contact_id,
        account_id=account_id,
        deal_id=deal_id,
        min_similarity=min_similarity,
    )

async def search_similar_contacts(
    query: str,
    limit: int = 5,
    min_similarity: float = 0.75,
    *,
    memory_service: MemoryService,
    state: AgentState
) -> list[ContactSimilarityResult]:
    return await memory_service.find_duplicate_contacts(
        candidate_text=query,
        team_id=state.team_id,
        threshold=min_similarity,
        limit=limit
    )

async def _resolve_deal_id(deal_id_or_name: str, db, team_id) -> UUID | None:
    """Resolve a deal UUID or name to a UUID."""
    from sqlalchemy import select
    from app.models.deal import Deal
    try:
        return UUID(deal_id_or_name)
    except (ValueError, AttributeError):
        pass
    result = await db.execute(
        select(Deal.id).where(
            Deal.team_id == team_id,
            Deal.name.ilike(f"%{deal_id_or_name}%"),
        )
    )
    row = result.first()
    return row[0] if row else None


async def search_similar_deals(
    deal_id: str,
    limit: int = 5,
    won_only: bool = False,
    *,
    memory_service: MemoryService,
    state: AgentState,
) -> list[DealSimilarityResult]:
    """Find deals similar to a given deal using vector similarity.

    Args:
        deal_id: UUID or name of the deal to find similar deals for.
        limit: Maximum number of results to return.
        won_only: If true, only return won deals.

    Returns:
        List of similar deals with similarity scores.
    """
    resolved = await _resolve_deal_id(deal_id, memory_service.db, state.team_id)
    if not resolved:
        return []
    return await memory_service.search_similar_deals(
        deal_id=resolved,
        team_id=state.team_id,
        limit=limit,
        won_only=won_only,
    )

async def search_activities_semantic(
    query: str,
    contact_id: UUID | None = None,
    deal_id: UUID | None = None,
    limit: int = 20,
    *,
    memory_service: MemoryService,
    state: AgentState
) -> list[ActivitySearchResult]:
    return await memory_service.search_activities_semantic(
        query=query,
        team_id=state.team_id,
        contact_id=contact_id,
        deal_id=deal_id,
        limit=limit
    )

async def recommend_products_for_deal(
    deal_id: UUID,
    limit: int = 5,
    *,
    memory_service: MemoryService,
    state: AgentState
) -> list[ProductRecommendation]:
    # Construct context from deal (mocking context creation here; in a real scenario, fetch deal details)
    deal_context = f"Deal ID: {deal_id}"
    return await memory_service.recommend_products_for_deal(
        deal_context=deal_context,
        team_id=state.team_id,
        limit=limit
    )
