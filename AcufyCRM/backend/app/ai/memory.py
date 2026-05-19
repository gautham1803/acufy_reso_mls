from __future__ import annotations
import datetime
from uuid import UUID
from dataclasses import dataclass
from typing import Any, Literal
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.config import Settings
from app.ai.llm import LLMClient
from app.models.memory import MemoryChunk

class MemoryChunkSummary(BaseModel):
    id: UUID
    content_preview: str
    created_at: datetime.datetime

class MemoryChunkWithScore(BaseModel):
    id: UUID
    content: str
    source_agent: str
    similarity_score: float
    created_at: datetime.datetime

class ContactSimilarityResult(BaseModel):
    contact_id: UUID
    name: str
    title: str | None
    account_name: str | None
    similarity_score: float

class AccountSimilarityResult(BaseModel):
    account_id: UUID
    name: str
    industry: str | None
    similarity_score: float

class DealSimilarityResult(BaseModel):
    deal_id: UUID
    name: str
    amount: float | None
    stage: str
    is_won: bool
    similarity_score: float

class ActivitySearchResult(BaseModel):
    activity_id: UUID
    type: str
    subject: str | None
    body_preview: str
    occurred_at: datetime.datetime
    similarity_score: float

class ProductRecommendation(BaseModel):
    product_id: UUID
    name: str
    price: float | None
    similarity_score: float
    reason: str

class MemoryService:
    def __init__(self, db: AsyncSession, llm: LLMClient):
        self.db = db
        self.llm = llm

    async def store(
        self,
        content: str,
        *,
        team_id: UUID,
        source_agent: str,
        contact_id: UUID | None = None,
        account_id: UUID | None = None,
        deal_id: UUID | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> MemoryChunk:
        embedding = await self.llm.embed(content, team_id=team_id)
        chunk = MemoryChunk(
            team_id=team_id,
            content=content,
            embedding=embedding,
            embedding_model=self.llm.settings.llm_embedding_model,
            source=source_agent,
            contact_id=contact_id,
            account_id=account_id,
            deal_id=deal_id,
            metadata_=metadata or {},
        )
        self.db.add(chunk)
        await self.db.flush()
        return chunk

    async def retrieve(
        self,
        query: str,
        *,
        team_id: UUID,
        limit: int = 10,
        contact_id: UUID | None = None,
        account_id: UUID | None = None,
        deal_id: UUID | None = None,
        min_similarity: float = 0.6,
    ) -> list[MemoryChunkWithScore]:
        query_embedding = await self.llm.embed(query, team_id=team_id)
        
        # SQL with Hybrid PGVector similarity + Postgres FTS
        stmt = text("""
        WITH vector_results AS (
            SELECT id,
                   1 - (embedding <=> :query_embedding::vector) AS vector_score
            FROM memory_chunks
            WHERE team_id = :team_id
              AND deleted_at IS NULL
              AND (contact_id = :contact_id OR :contact_id IS NULL)
              AND (account_id = :account_id OR :account_id IS NULL)
              AND (deal_id = :deal_id OR :deal_id IS NULL)
            ORDER BY embedding <=> :query_embedding::vector
            LIMIT 20
        ),
        fts_results AS (
            SELECT id,
                   ts_rank(to_tsvector('english', content),
                           plainto_tsquery('english', :query_text)) AS fts_score
            FROM memory_chunks
            WHERE team_id = :team_id
              AND deleted_at IS NULL
              AND (contact_id = :contact_id OR :contact_id IS NULL)
              AND (account_id = :account_id OR :account_id IS NULL)
              AND (deal_id = :deal_id OR :deal_id IS NULL)
              AND to_tsvector('english', content) @@ plainto_tsquery('english', :query_text)
            LIMIT 20
        ),
        combined AS (
            SELECT 
                COALESCE(v.id, f.id) AS id,
                COALESCE(v.vector_score, 0) * 0.7 + COALESCE(f.fts_score, 0) * 0.3 AS hybrid_score,
                COALESCE(v.vector_score, 0) AS v_score
            FROM vector_results v
            FULL OUTER JOIN fts_results f ON v.id = f.id
            WHERE COALESCE(v.vector_score, 0) >= :min_similarity
               OR f.fts_score IS NOT NULL
        )
        SELECT mc.id, mc.content, mc.source, mc.created_at, c.hybrid_score
        FROM combined c
        JOIN memory_chunks mc ON mc.id = c.id
        ORDER BY c.hybrid_score DESC
        LIMIT :limit
        """)
        
        result = await self.db.execute(stmt, {
            "query_embedding": str(query_embedding),
            "query_text": query,
            "team_id": str(team_id),
            "contact_id": str(contact_id) if contact_id else None,
            "account_id": str(account_id) if account_id else None,
            "deal_id": str(deal_id) if deal_id else None,
            "min_similarity": min_similarity,
            "limit": limit
        })
        
        rows = result.all()
        return [
            MemoryChunkWithScore(
                id=row.id,
                content=row.content,
                source_agent=row.source,
                similarity_score=float(row.hybrid_score),
                created_at=row.created_at
            ) for row in rows
        ]

    async def forget(self, chunk_id: UUID, *, team_id: UUID) -> None:
        """Soft-delete a memory chunk (GDPR deletion support)."""
        stmt = text("UPDATE memory_chunks SET deleted_at = NOW() WHERE id = :chunk_id AND team_id = :team_id")
        await self.db.execute(stmt, {"chunk_id": str(chunk_id), "team_id": str(team_id)})
        await self.db.flush()

    # Use Case 4 & 2
    async def find_duplicate_contacts(
        self,
        candidate_text: str,
        *,
        team_id: UUID,
        threshold: float = 0.88,
        limit: int = 5
    ) -> list[ContactSimilarityResult]:
        candidate_embedding = await self.llm.embed(candidate_text, team_id=team_id)
        stmt = text("""
        SELECT c.id, c.first_name, c.last_name, c.title, a.name as account_name,
               1 - (c.search_embedding <=> :candidate_embedding::vector) AS similarity
        FROM contacts c
        LEFT JOIN accounts a ON c.account_id = a.id
        WHERE c.team_id = :team_id
          AND c.deleted_at IS NULL
          AND c.search_embedding IS NOT NULL
          AND 1 - (c.search_embedding <=> :candidate_embedding::vector) >= :threshold
        ORDER BY c.search_embedding <=> :candidate_embedding::vector
        LIMIT :limit
        """)
        
        res = await self.db.execute(stmt, {
            "candidate_embedding": str(candidate_embedding),
            "team_id": str(team_id),
            "threshold": threshold,
            "limit": limit
        })
        return [
            ContactSimilarityResult(
                contact_id=row.id,
                name=f"{row.first_name} {row.last_name}",
                title=row.title,
                account_name=row.account_name,
                similarity_score=float(row.similarity)
            ) for row in res
        ]

    # Use Case 3
    async def search_similar_deals(
        self,
        deal_id: UUID,
        *,
        team_id: UUID,
        limit: int = 3,
        won_only: bool = False
    ) -> list[DealSimilarityResult]:
        # Check if target deal has an embedding first
        check = await self.db.execute(
            text("SELECT search_embedding IS NOT NULL FROM deals WHERE id = :id AND team_id = :tid LIMIT 1"),
            {"id": str(deal_id), "tid": str(team_id)},
        )
        row = check.first()
        if not row or not row[0]:
            return []

        stmt = text("""
        WITH target_deal AS (
            SELECT search_embedding FROM deals WHERE id = :deal_id AND team_id = :team_id LIMIT 1
        )
        SELECT d.id, d.name, d.amount, ds.name as stage_name, COALESCE(ds.is_won, false) as is_won,
               1 - (d.search_embedding <=> (SELECT search_embedding FROM target_deal)::vector) AS similarity
        FROM deals d
        LEFT JOIN deal_stages ds ON d.stage_id = ds.id
        WHERE d.team_id = :team_id
          AND d.id != :deal_id
          AND d.deleted_at IS NULL
          AND d.search_embedding IS NOT NULL
          AND (:won_only = FALSE OR ds.is_won = TRUE)
        ORDER BY d.search_embedding <=> (SELECT search_embedding FROM target_deal)::vector
        LIMIT :limit
        """)
        res = await self.db.execute(stmt, {
            "deal_id": str(deal_id),
            "team_id": str(team_id),
            "won_only": won_only,
            "limit": limit
        })
        return [
            DealSimilarityResult(
                deal_id=row.id,
                name=row.name,
                amount=float(row.amount) if row.amount is not None else None,
                stage=row.stage_name or "Unknown",
                is_won=bool(row.is_won),
                similarity_score=float(row.similarity)
            ) for row in res
        ]

    # Use Case 5
    async def search_activities_semantic(
        self,
        query: str,
        *,
        team_id: UUID,
        contact_id: UUID | None = None,
        deal_id: UUID | None = None,
        limit: int = 20,
    ) -> list[ActivitySearchResult]:
        query_embedding = await self.llm.embed(query, team_id=team_id)
        stmt = text("""
        SELECT a.id, a.type, a.subject, substring(a.body from 1 for 200) as body_preview, a.occurred_at,
               1 - (a.body_embedding <=> :query_embedding::vector) AS similarity
        FROM activities a
        WHERE a.team_id = :team_id
          AND a.deleted_at IS NULL
          AND a.body_embedding IS NOT NULL
          AND (a.contact_id = :contact_id OR :contact_id IS NULL)
          AND (a.deal_id = :deal_id OR :deal_id IS NULL)
        ORDER BY a.body_embedding <=> :query_embedding::vector
        LIMIT :limit
        """)
        res = await self.db.execute(stmt, {
            "query_embedding": str(query_embedding),
            "team_id": str(team_id),
            "contact_id": str(contact_id) if contact_id else None,
            "deal_id": str(deal_id) if deal_id else None,
            "limit": limit
        })
        return [
            ActivitySearchResult(
                activity_id=row.id,
                type=row.type,
                subject=row.subject,
                body_preview=row.body_preview or "",
                occurred_at=row.occurred_at,
                similarity_score=float(row.similarity)
            ) for row in res
        ]

    # Use Case 6
    async def recommend_products_for_deal(
        self,
        deal_context: str,
        *,
        team_id: UUID,
        limit: int = 5,
    ) -> list[ProductRecommendation]:
        query_embedding = await self.llm.embed(deal_context, team_id=team_id)
        stmt = text("""
        SELECT p.id, p.name, p.price,
               1 - (p.search_embedding <=> :query_embedding::vector) AS similarity
        FROM products p
        WHERE p.team_id = :team_id
          AND p.deleted_at IS NULL
          AND p.search_embedding IS NOT NULL
        ORDER BY p.search_embedding <=> :query_embedding::vector
        LIMIT :limit
        """)
        res = await self.db.execute(stmt, {
            "query_embedding": str(query_embedding),
            "team_id": str(team_id),
            "limit": limit
        })
        recommendations = []
        for row in res:
            # Short LLM generation for reason inside the orchestration loop usually,
            # but we can mock or do it fully here. For now we will return placeholder reasoning
            # to be filled by the agent prompt.
            recommendations.append(ProductRecommendation(
                product_id=row.id,
                name=row.name,
                price=float(row.price) if row.price is not None else None,
                similarity_score=float(row.similarity),
                reason="Recommended based on high semantic alignment to deal requirements."
            ))
        return recommendations
