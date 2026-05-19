"""WebSocket router + ws-token endpoint."""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from uuid import UUID

import structlog
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi import status as http_status
from pydantic import BaseModel
from redis.asyncio import Redis

from app.core.auth.dependencies import AuthUser
from app.core.config import settings
from app.core.redis import RedisClient, get_redis_pool
from app.events.bus import team_pubsub_channel

logger = structlog.get_logger(__name__)

router = APIRouter(tags=["WebSocket"])


class WsTokenResponse(BaseModel):
    token: str
    expires_in: int = 60


def _make_ws_token(user_id: UUID, team_id: UUID) -> str:
    exp = int(time.time()) + 60
    msg = f"{user_id}:{team_id}:{exp}"
    sig = hmac.new(
        settings.app_secret_key.encode(),
        msg.encode(),
        hashlib.sha256,
    ).hexdigest()
    return f"{msg}:{sig}"


def _verify_ws_token(token: str) -> tuple[UUID, UUID] | None:
    parts = token.split(":")
    if len(parts) != 4:
        return None
    user_id_str, team_id_str, exp_str, sig = parts
    expected = hmac.new(
        settings.app_secret_key.encode(),
        f"{user_id_str}:{team_id_str}:{exp_str}".encode(),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    if int(exp_str) < int(time.time()):
        return None
    return UUID(user_id_str), UUID(team_id_str)


@router.post("/auth/ws-token", response_model=WsTokenResponse)
async def get_ws_token(user: AuthUser, redis: RedisClient):
    token = _make_ws_token(user.user_id, user.team_id)
    # Store in Redis with 60s TTL as double-spend guard
    await redis.setex(f"ws:token:{token}", 60, "1")
    return WsTokenResponse(token=token)


@router.websocket("/ws")
async def websocket_endpoint(ws: WebSocket, token: str):
    ids = _verify_ws_token(token)
    if ids is None:
        await ws.close(code=4001)
        return

    user_id, team_id = ids

    # Consume one-time token from Redis
    redis = await get_redis_pool()
    consumed = await redis.getdel(f"ws:token:{token}")
    if not consumed:
        await ws.close(code=4001)
        return

    await ws.accept()
    channel = team_pubsub_channel(team_id)
    pubsub = redis.pubsub()
    await pubsub.subscribe(channel)
    log = logger.bind(user_id=str(user_id), team_id=str(team_id))
    log.info("ws.connected")

    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                data = message["data"]
                if isinstance(data, bytes):
                    data = data.decode()
                await ws.send_text(data)
    except WebSocketDisconnect:
        log.info("ws.disconnected")
    finally:
        await pubsub.unsubscribe(channel)
        await pubsub.aclose()
