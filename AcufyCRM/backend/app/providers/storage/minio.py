"""MinIO / S3-compatible storage provider."""
from __future__ import annotations

from uuid import UUID

import structlog
from miniopy_async import Minio
from miniopy_async.error import S3Error

from app.core.config import settings
from app.providers.storage.base import StorageProvider

logger: structlog.BoundLogger = structlog.get_logger(__name__)


class MinioStorageProvider:
    """Upload/download/delete objects via MinIO async client."""

    def __init__(self) -> None:
        endpoint = settings.minio_endpoint.replace("http://", "").replace("https://", "")
        secure = settings.minio_endpoint.startswith("https://")
        self._client = Minio(
            endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=secure,
        )
        self._bucket = settings.storage_bucket

    async def _ensure_bucket(self) -> None:
        exists = await self._client.bucket_exists(self._bucket)
        if not exists:
            await self._client.make_bucket(self._bucket)

    async def upload(
        self,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
        *,
        team_id: UUID,
    ) -> str:
        import io

        await self._ensure_bucket()
        await self._client.put_object(
            self._bucket,
            key,
            io.BytesIO(data),
            length=len(data),
            content_type=content_type,
            metadata={"x-team-id": str(team_id)},
        )
        logger.info("minio.uploaded", key=key, size=len(data), team_id=str(team_id))
        return key

    async def get_presigned_url(self, key: str, expires_in: int = 3600) -> str:
        from datetime import timedelta

        url = await self._client.presigned_get_object(
            self._bucket, key, expires=timedelta(seconds=expires_in)
        )
        return url

    async def delete(self, key: str) -> None:
        await self._client.remove_object(self._bucket, key)
        logger.info("minio.deleted", key=key)
