"""AWS S3 storage provider."""
from __future__ import annotations

from uuid import UUID

import structlog

from app.core.config import settings
from app.providers.storage.base import StorageProvider

logger: structlog.BoundLogger = structlog.get_logger(__name__)


class S3StorageProvider:
    """Upload/download/delete objects via AWS S3 using aiobotocore."""

    def __init__(self) -> None:
        self._bucket = settings.storage_bucket
        self._region = settings.aws_region

    def _session(self):  # type: ignore[return]
        import aiobotocore.session as aio_session
        return aio_session.get_session()

    async def upload(
        self,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
        *,
        team_id: UUID,
    ) -> str:
        async with self._session().create_client(
            "s3",
            region_name=self._region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
        ) as client:
            await client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=data,
                ContentType=content_type,
                Metadata={"x-team-id": str(team_id)},
            )
        logger.info("s3.uploaded", key=key, size=len(data), team_id=str(team_id))
        return key

    async def get_presigned_url(self, key: str, expires_in: int = 3600) -> str:
        async with self._session().create_client(
            "s3",
            region_name=self._region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
        ) as client:
            url = await client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self._bucket, "Key": key},
                ExpiresIn=expires_in,
            )
        return url

    async def delete(self, key: str) -> None:
        async with self._session().create_client(
            "s3",
            region_name=self._region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
        ) as client:
            await client.delete_object(Bucket=self._bucket, Key=key)
        logger.info("s3.deleted", key=key)
