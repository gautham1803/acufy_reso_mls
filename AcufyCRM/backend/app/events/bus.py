"""Redis Streams event bus + Redis Pub/Sub for WebSocket broadcast.

Two distinct transports:
  - Redis Streams  : durable, consumer-group-based, for arq workers
  - Redis Pub/Sub  : ephemeral, for real-time WebSocket broadcast

Usage::
    from app.events.bus import publish, get_redis_client

    await publish(redis, event_type, payload, team_id=team_id)
"""
from __future__ import annotations

import json
from typing import Any
from uuid import UUID

import structlog
from redis.asyncio import Redis, from_url

from app.core.config import settings

logger: structlog.BoundLogger = structlog.get_logger(__name__)

_STREAM_PREFIX = "acufy:events"
_PUBSUB_CHANNEL_PREFIX = "team"

# ── Module-level Redis client (lazy init) ─────────────────────────────────────
_redis_client: Redis | None = None  # type: ignore[type-arg]


def get_redis_client() -> Redis:  # type: ignore[type-arg]
    """Return the module-level Redis client, initialising it on first call."""
    global _redis_client
    if _redis_client is None:
        _redis_client = from_url(str(settings.redis_url), decode_responses=True)
    return _redis_client


async def close_redis() -> None:
    """Close the module-level Redis client."""
    global _redis_client
    if _redis_client is not None:
        await _redis_client.aclose()
        _redis_client = None


# ── Core publish function ─────────────────────────────────────────────────────

async def publish(
    redis: Redis,  # type: ignore[type-arg]
    event_type: str,
    payload: dict[str, Any],
    *,
    team_id: UUID,
) -> None:
    """Publish a domain event to Redis Streams AND Pub/Sub channel."""
    serialised = json.dumps(payload, default=str)
    team_id_str = str(team_id)

    stream_key = f"{_STREAM_PREFIX}:{event_type}"
    entry = {"event_type": event_type, "team_id": team_id_str, "payload": serialised}
    try:
        entry_id = await redis.xadd(stream_key, entry)
        logger.debug("event.stream_published", stream=stream_key, entry_id=entry_id)
    except Exception as exc:
        logger.error("event.stream_publish_failed", event_type=event_type, error=str(exc))

    channel = f"{_PUBSUB_CHANNEL_PREFIX}:{team_id_str}"
    message = json.dumps({"type": event_type, "data": payload}, default=str)
    try:
        await redis.publish(channel, message)
        logger.debug("event.pubsub_published", channel=channel, type=event_type)
    except Exception as exc:
        logger.error("event.pubsub_publish_failed", event_type=event_type, error=str(exc))


def team_pubsub_channel(team_id: UUID) -> str:
    return f"{_PUBSUB_CHANNEL_PREFIX}:{team_id}"


async def consume_events(
    redis: Redis,  # type: ignore[type-arg]
    event_type: str,
    consumer_group: str,
    consumer_name: str,
    *,
    count: int = 10,
    block_ms: int = 5000,
) -> list[dict[str, Any]]:
    """Read events from a Redis Stream consumer group (creates group if needed)."""
    stream_key = f"{_STREAM_PREFIX}:{event_type}"
    try:
        await redis.xgroup_create(stream_key, consumer_group, id="0", mkstream=True)
    except Exception:
        pass

    messages = await redis.xreadgroup(
        groupname=consumer_group,
        consumername=consumer_name,
        streams={stream_key: ">"},
        count=count,
        block=block_ms,
    )

    events: list[dict[str, Any]] = []
    for _, entries in (messages or []):
        for entry_id, fields in entries:
            events.append({
                "id": entry_id,
                "event_type": fields.get("event_type", ""),
                "team_id": fields.get("team_id", ""),
                "payload": json.loads(fields.get("payload", "{}")),
            })
    return events


async def ack_event(
    redis: Redis,  # type: ignore[type-arg]
    event_type: str,
    consumer_group: str,
    entry_id: str,
) -> None:
    stream_key = f"{_STREAM_PREFIX}:{event_type}"
    await redis.xack(stream_key, consumer_group, entry_id)
