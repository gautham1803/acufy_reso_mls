"""Redis async client dependency for FastAPI routes and lifespan."""
from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from redis.asyncio import Redis, from_url

from app.core.config import settings

_pool: Redis | None = None  # type: ignore[type-arg]


def get_redis_pool() -> Redis:  # type: ignore[type-arg]
    """Return (or create) the shared Redis connection pool."""
    global _pool
    if _pool is None:
        _pool = from_url(
            str(settings.redis_url),
            decode_responses=True,
            max_connections=20,
        )
    return _pool


async def close_redis_pool() -> None:
    global _pool
    if _pool is not None:
        await _pool.aclose()
        _pool = None


async def get_redis() -> AsyncGenerator[Redis, None]:  # type: ignore[type-arg]
    """FastAPI dependency — yields a Redis client from the shared pool."""
    yield get_redis_pool()


RedisClient = Annotated[Redis, Depends(get_redis)]  # type: ignore[type-arg]
