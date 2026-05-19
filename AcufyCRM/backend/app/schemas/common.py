"""Shared Pydantic v2 schemas: pagination cursors, sort params, error envelopes."""
from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PageParams(BaseModel):
    cursor: str | None = Field(None, description="Opaque pagination cursor from previous response")
    limit: int = Field(50, ge=1, le=200)
    sort_by: str = Field("created_at")
    sort_dir: str = Field("desc", pattern="^(asc|desc)$")


class Page(BaseModel, Generic[T]):
    items: list[T]
    next_cursor: str | None = None
    has_more: bool = False
    limit: int = 50
