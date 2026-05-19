"""Cursor-based keyset pagination helpers.

Cursor encodes the last-seen row's (sort_value, id) as base64(JSON).
Default sort: created_at DESC, id DESC (stable for all TenantMixin tables).
"""
from __future__ import annotations

import base64
import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, TypeVar
from uuid import UUID

from sqlalchemy import Column, Select, and_, or_, text
from sqlalchemy.ext.asyncio import AsyncSession

_DEFAULT_LIMIT = 50
_MAX_LIMIT = 1000

T = TypeVar("T")


@dataclass
class PageResult:
    items: list[Any]
    next_cursor: str | None
    has_more: bool
    total_hint: int | None = None  # optional COUNT(*) for UI


def encode_cursor(sort_val: Any, row_id: UUID) -> str:
    data = {"v": str(sort_val), "id": str(row_id)}
    return base64.urlsafe_b64encode(json.dumps(data).encode()).decode()


def decode_cursor(cursor: str) -> tuple[str, UUID]:
    try:
        raw = json.loads(base64.urlsafe_b64decode(cursor.encode()))
        return raw["v"], UUID(raw["id"])
    except Exception as exc:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid pagination cursor: {exc}",
        )


def clamp_limit(limit: int) -> int:
    return max(1, min(limit, _MAX_LIMIT))


def paginate(items: list[T], limit: int, sort_key: str = "created_at") -> PageResult:
    """Slice a raw list to `limit` items and compute next_cursor."""
    limit = clamp_limit(limit)
    has_more = len(items) > limit
    page = items[:limit]
    cursor = None
    if has_more and page:
        last = page[-1]
        sort_val = getattr(last, sort_key, None) or getattr(last, "created_at", None)
        cursor = encode_cursor(sort_val, last.id)
    return PageResult(items=page, next_cursor=cursor, has_more=has_more)
