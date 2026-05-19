"""Document Pydantic v2 schemas."""
from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class UploadUrlRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=512)
    mime_type: str = Field(..., min_length=1, max_length=255)
    size_bytes: int = Field(..., gt=0, le=500 * 1024 * 1024)  # 500 MB max
    deal_id: UUID | None = None
    contact_id: UUID | None = None


class UploadUrlResponse(BaseModel):
    document_id: UUID
    upload_url: str
    storage_key: str
    expires_in: int = 900  # 15 min


class DocumentRegister(BaseModel):
    document_id: UUID
    name: str = Field(..., min_length=1, max_length=512)
    storage_key: str
    mime_type: str
    size_bytes: int = Field(..., gt=0)
    deal_id: UUID | None = None
    contact_id: UUID | None = None


class DocumentOut(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    team_id: UUID
    name: str
    storage_key: str
    mime_type: str
    size_bytes: int
    deal_id: UUID | None
    contact_id: UUID | None
    uploaded_by: UUID
    download_url: str | None = None  # injected after load
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
