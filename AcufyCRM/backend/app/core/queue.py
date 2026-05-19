"""Lightweight ARQ pool helper — enqueue background jobs from anywhere."""
from __future__ import annotations


async def enqueue_job(name: str, *args: object) -> None:
    """Enqueue a single ARQ job and immediately close the transient pool."""
    from arq import create_pool
    from arq.connections import RedisSettings
    from app.core.config import settings

    pool = await create_pool(
        RedisSettings.from_dsn(str(settings.redis_url)),
        default_queue_name=settings.arq_queue_name,
    )
    try:
        await pool.enqueue_job(name, *args)
    finally:
        await pool.aclose()
