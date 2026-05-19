"""Document service — pre-signed upload/download URLs via storage provider."""
from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import write_audit
from app.models.document import Document
from app.providers.factory import get_storage_provider
from app.schemas.documents import DocumentOut, DocumentRegister, UploadUrlRequest, UploadUrlResponse


def _base_q(team_id: UUID):
    return select(Document).where(Document.team_id == team_id, Document.deleted_at.is_(None))


async def generate_upload_url(
    team_id: UUID, user_id: UUID, data: UploadUrlRequest
) -> UploadUrlResponse:
    provider = get_storage_provider()
    doc_id = uuid4()
    storage_key = f"teams/{team_id}/documents/{doc_id}/{data.name}"
    upload_url = await provider.get_presigned_url(storage_key, expires_in=900)
    return UploadUrlResponse(
        document_id=doc_id,
        upload_url=upload_url,
        storage_key=storage_key,
        expires_in=900,
    )


async def register_document(
    session: AsyncSession, team_id: UUID, user_id: UUID, data: DocumentRegister
) -> Document:
    doc = Document(
        id=data.document_id,
        team_id=team_id,
        uploaded_by=user_id,
        name=data.name,
        storage_key=data.storage_key,
        mime_type=data.mime_type,
        size_bytes=data.size_bytes,
        deal_id=data.deal_id,
        contact_id=data.contact_id,
    )
    session.add(doc)
    await session.flush()
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="document",
                      entity_id=doc.id, action="upload", new_value=data.model_dump(mode="json"))
    await session.commit()
    await session.refresh(doc)
    return doc


async def get_document_with_url(
    session: AsyncSession, team_id: UUID, document_id: UUID
) -> DocumentOut:
    doc = (await session.execute(_base_q(team_id).where(Document.id == document_id))).scalar_one_or_none()
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Document not found")
    provider = get_storage_provider()
    download_url = await provider.get_presigned_url(doc.storage_key, expires_in=3600)
    out = DocumentOut.model_validate(doc)
    out.download_url = download_url
    return out


async def delete_document(
    session: AsyncSession, team_id: UUID, user_id: UUID, document_id: UUID
) -> None:
    doc = (await session.execute(_base_q(team_id).where(Document.id == document_id))).scalar_one_or_none()
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Document not found")
    doc.deleted_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="document",
                      entity_id=doc.id, action="delete")
    await session.commit()
