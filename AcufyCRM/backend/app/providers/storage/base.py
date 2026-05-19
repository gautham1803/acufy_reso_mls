"""Storage provider — Protocol + shared result types."""
from __future__ import annotations

from typing import Protocol, runtime_checkable
from uuid import UUID


@runtime_checkable
class StorageProvider(Protocol):
    """Abstract interface for object storage (MinIO / S3-compatible)."""

    async def upload(
        self,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
        *,
        team_id: UUID,
    ) -> str:
        """Upload bytes and return the canonical storage key (not a URL)."""
        ...

    async def get_presigned_url(self, key: str, expires_in: int = 3600) -> str:
        """Return a pre-signed download URL for the given key."""
        ...

    async def delete(self, key: str) -> None:
        """Delete an object by key."""
        ...
