"""Search API endpoints."""
from typing import List, Optional, Any
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_mls_db, get_db
from app.schemas.common import APIResponse
from app.services.search import SearchService

router = APIRouter(prefix="/api/v1/search", tags=["search"])


@router.get("/autocomplete", response_model=APIResponse[List[str]])
async def autocomplete(
    query: str = Query(..., min_length=2, description="Search term for addresses/cities"),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_mls_db),
) -> APIResponse[List[str]]:
    """
    Autocomplete for addresses and cities.
    Returns matching addresses and cities based on fuzzy search.
    """
    try:
        results = await SearchService.autocomplete(db, query, limit=limit)
        return APIResponse(data=results)
    except Exception:
        return APIResponse(data=[])


@router.get("/suggestions", response_model=APIResponse[List[dict]])
async def get_suggestions(
    query: Optional[str] = Query(None, description="Optional city search filter"),
    limit: int = Query(8, ge=1, le=50),
    db: AsyncSession = Depends(get_mls_db),
) -> APIResponse[List[dict]]:
    """
    Get neighbourhood/city suggestions with property count context.
    Returns list of cities with their states and active property counts.
    """
    try:
        results = await SearchService.get_suggestions(db, query, limit=limit)
        return APIResponse(data=results)
    except Exception:
        return APIResponse(data=[])


@router.post("/nlp", response_model=APIResponse[Any])
async def nlp_search(
    query: str = Query(..., description="Natural language search query"),
    db: AsyncSession = Depends(get_mls_db),
) -> APIResponse[Any]:
    """
    NLP search using LangGraph agent (GPT-4o).
    Parses natural language, extracts filters, and returns matching listings.
    Example: "3 bed house in Austin TX under $500k"
    """
    try:
        from app.agents.search_agent import run_search_agent
        result = await run_search_agent(query, db)
        return APIResponse(data=result)
    except Exception as e:
        return APIResponse(data={"listings": [], "query": query, "error": str(e)})


@router.post("/vector", response_model=APIResponse[Any])
async def vector_search(
    query: str = Query(..., description="Search query text (will be embedded)"),
    limit: int = Query(10, ge=1, le=50),
    min_price: Optional[int] = Query(None),
    max_price: Optional[int] = Query(None),
    app_db: AsyncSession = Depends(get_db),
) -> APIResponse[Any]:
    """
    Vector similarity search using embeddings.
    Embeds the query text and finds semantically similar listings.
    Returns empty results until embeddings are generated (Phase 6 task).
    """
    try:
        from app.services.embedding import embed_text
        embedding = await embed_text(query)
        results = await SearchService.vector_search(
            app_db,
            embedding=embedding,
            limit=limit,
            min_price=min_price,
            max_price=max_price,
        )
        return APIResponse(data=results)
    except Exception as e:
        return APIResponse(data=[])
