"""arq WorkerSettings — wire all 7 job functions."""
from __future__ import annotations

import structlog
from arq.connections import RedisSettings
from arq.cron import cron
from redis.asyncio import Redis

from app.core.config import settings
from app.workers.jobs import (
    calendar_sync,
    enrich_contact,
    monthly_market_report,
    nurture_sweep,
    process_consent_revocation,
    process_csv_import,
    process_document,
    schedule_tour,
    send_approved_message,
)
from app.workers.pipeline import pipeline_sweep, qualify_new_lead

logger = structlog.get_logger(__name__)


async def startup(ctx: dict) -> None:
    from redis.asyncio import Redis
    ctx["redis"] = Redis.from_url(str(settings.redis_url), decode_responses=False)
    logger.info("worker.startup")


async def shutdown(ctx: dict) -> None:
    if "redis" in ctx:
        await ctx["redis"].aclose()
    logger.info("worker.shutdown")


class WorkerSettings:
    functions = [
        enrich_contact,
        process_document,
        nurture_sweep,
        calendar_sync,
        send_approved_message,
        process_consent_revocation,
        process_csv_import,
        schedule_tour,
        pipeline_sweep,
        qualify_new_lead,
        monthly_market_report,
    ]
    cron_jobs = [
        cron(pipeline_sweep, hour={0, 6, 12, 18}, minute=0, run_at_startup=False),
        cron(monthly_market_report, hour=9, minute=0, run_at_startup=False),
    ]
    on_startup = startup
    on_shutdown = shutdown
    max_jobs = settings.arq_max_jobs
    queue_name = settings.arq_queue_name
    redis_settings = RedisSettings.from_dsn(str(settings.redis_url))
