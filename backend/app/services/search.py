"""Search service for autocomplete, suggestions, and vector search."""
from typing import List, Optional
from sqlalchemy import select, func, distinct, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import UUID

from app.models.property import Property


class SearchService:
    """Service for search queries including autocomplete and suggestions."""

    @staticmethod
    async def autocomplete(
        db: AsyncSession, query: str, limit: int = 10
    ) -> List[str]:
        """
        Autocomplete for addresses and cities using fuzzy matching.
        Returns a list of matching addresses and cities.
        """
        if not query or len(query.strip()) < 2:
            return []

        search_term = f"%{query}%"

        try:
            # Search for addresses and cities
            address_query = select(
                func.concat(
                    Property.address_line_1,
                    ", ",
                    Property.city,
                    ", ",
                    Property.state_or_province,
                ).distinct()
            ).where(
                and_(
                    Property.address_line_1.ilike(search_term),
                    Property.address_line_1.isnot(None),
                    Property.city.isnot(None),
                    Property.state_or_province.isnot(None),
                )
            ).limit(limit)

            result = await db.execute(address_query)
            addresses = [row[0] for row in result.all() if row[0]]

            # If we have enough results, return them
            if len(addresses) >= limit:
                return addresses[:limit]

            # Otherwise, supplement with city matches
            remaining = limit - len(addresses)
            city_query = select(
                func.concat(Property.city, ", ", Property.state_or_province).distinct()
            ).where(
                and_(
                    Property.city.ilike(search_term),
                    Property.city.isnot(None),
                    Property.state_or_province.isnot(None),
                )
            ).limit(remaining)

            result = await db.execute(city_query)
            cities = [row[0] for row in result.all() if row[0]]

            return addresses + cities
        except Exception:
            return []

    @staticmethod
    async def get_suggestions(
        db: AsyncSession, query: Optional[str] = None, limit: int = 8
    ) -> List[dict]:
        """
        Get neighbourhood suggestions with city, state, and property count context.
        If query provided, filters by matching cities.
        """
        try:
            filters = []
            if query and len(query.strip()) >= 2:
                search_term = f"%{query}%"
                filters.append(Property.city.ilike(search_term))

            # Get distinct cities with property counts
            city_count_query = select(
                Property.city,
                Property.state_or_province,
                func.count(Property.id).label("property_count"),
            ).where(
                and_(
                    Property.city.isnot(None),
                    Property.state_or_province.isnot(None),
                    *filters,
                )
            ).group_by(
                Property.city, Property.state_or_province
            ).order_by(
                func.count(Property.id).desc()
            ).limit(limit)

            result = await db.execute(city_count_query)
            rows = result.all()

            return [
                {
                    "city": row[0],
                    "state": row[1],
                    "property_count": row[2],
                }
                for row in rows
            ]
        except Exception:
            return []

    @staticmethod
    async def vector_search(
        db: AsyncSession,
        embedding: List[float],
        limit: int = 10,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
    ) -> List[dict]:
        """
        Vector similarity search using cosine similarity on stored JSONB embeddings.
        Returns listings sorted by similarity to the provided embedding vector.
        """
        from app.models.listing_embeddings import ListingEmbeddings
        from sqlalchemy import cast
        from sqlalchemy.dialects.postgresql import JSONB

        try:
            # Build the query against app db embeddings table
            # We do cosine similarity in Python since pgvector VECTOR type isn't available
            result = await db.execute(
                select(ListingEmbeddings.listing_id, ListingEmbeddings.embedding)
                .where(ListingEmbeddings.embedding.isnot(None))
                .limit(1000)
            )
            rows = result.all()

            if not rows:
                return []

            # Compute cosine similarity
            def cosine_sim(a: List[float], b: List[float]) -> float:
                dot = sum(x * y for x, y in zip(a, b))
                norm_a = sum(x * x for x in a) ** 0.5
                norm_b = sum(x * x for x in b) ** 0.5
                if norm_a == 0 or norm_b == 0:
                    return 0.0
                return dot / (norm_a * norm_b)

            scored = [
                (row[0], cosine_sim(embedding, row[1]))
                for row in rows
                if isinstance(row[1], list)
            ]
            scored.sort(key=lambda x: x[1], reverse=True)

            return [
                {"listing_id": listing_id, "similarity": score}
                for listing_id, score in scored[:limit]
            ]

        except Exception:
            return []
