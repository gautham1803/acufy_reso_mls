"""OpenAI embedding service for generating and storing property embeddings."""
import asyncio
import logging
from typing import List, Optional

from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)

# Single shared client instance
_openai_client: Optional[AsyncOpenAI] = None

EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMENSIONS = 1536

# Semaphore to limit concurrent OpenAI calls
_semaphore = asyncio.Semaphore(10)


def get_openai_client() -> AsyncOpenAI:
    global _openai_client
    if _openai_client is None:
        _openai_client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _openai_client


def build_listing_text(listing) -> str:
    """Build a text representation of a listing for embedding."""
    parts = []

    # Address and location
    address_parts = [listing.address_line_1, listing.city, listing.state_or_province, listing.postal_code]
    address = ", ".join(p for p in address_parts if p)
    if address:
        parts.append(f"Address: {address}")

    # Property type
    if listing.property_type:
        parts.append(f"Property type: {listing.property_type}")

    # Core features
    if listing.bedrooms is not None:
        parts.append(f"Bedrooms: {int(listing.bedrooms)}")
    if listing.bathrooms_full is not None:
        parts.append(f"Bathrooms: {float(listing.bathrooms_full)}")
    if listing.living_area is not None:
        parts.append(f"Living area: {int(listing.living_area)} sq ft")
    if listing.lot_size_area is not None:
        parts.append(f"Lot size: {int(listing.lot_size_area)} sq ft")

    # Price and status
    if listing.list_price is not None:
        parts.append(f"Price: ${int(listing.list_price):,}")
    if listing.status:
        parts.append(f"Status: {listing.status}")

    # Year built
    if listing.year_built:
        parts.append(f"Year built: {listing.year_built}")

    # Description
    if listing.public_remarks:
        parts.append(f"Description: {listing.public_remarks[:500]}")

    return "\n".join(parts)


async def embed_text(text: str) -> List[float]:
    """Generate embedding for text using OpenAI text-embedding-3-small."""
    async with _semaphore:
        client = get_openai_client()
        response = await client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=text.replace("\n", " "),
            dimensions=EMBEDDING_DIMENSIONS,
        )
        return response.data[0].embedding


async def embed_texts_batch(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for multiple texts in a single OpenAI API call.
    Batches up to 100 texts per request to optimize throughput.
    """
    results = []
    batch_size = 100

    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        async with _semaphore:
            client = get_openai_client()
            response = await client.embeddings.create(
                model=EMBEDDING_MODEL,
                input=[t.replace("\n", " ") for t in batch],
                dimensions=EMBEDDING_DIMENSIONS,
            )
            batch_embeddings = [item.embedding for item in sorted(response.data, key=lambda x: x.index)]
            results.extend(batch_embeddings)

    return results


async def embed_listing(listing_id: int, listing) -> Optional[List[float]]:
    """Generate embedding for a listing from its text representation."""
    try:
        text = build_listing_text(listing)
        if not text.strip():
            logger.warning(f"No text to embed for listing {listing_id}")
            return None
        embedding = await embed_text(text)
        return embedding
    except Exception as e:
        logger.error(f"Failed to embed listing {listing_id}: {e}")
        return None
