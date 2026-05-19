"""arq worker entry point — delegates to app.workers.settings.WorkerSettings.

Run with:
    python -m arq app.workers.main.WorkerSettings
"""
from __future__ import annotations

from arq.connections import ArqRedis, create_pool, RedisSettings

from app.core.config import settings

# Re-export so arq can resolve `app.workers.main.WorkerSettings`
from app.workers.settings import WorkerSettings as WorkerSettings  # noqa: F401


async def get_arq_pool() -> ArqRedis:
    """Create a transient arq pool for enqueuing jobs from web workers."""
    return await create_pool(
        RedisSettings.from_dsn(str(settings.redis_url)),
        default_queue_name=settings.arq_queue_name,
    )


__all__ = ["WorkerSettings", "get_arq_pool"]
