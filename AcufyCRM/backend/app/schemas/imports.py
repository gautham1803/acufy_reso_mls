"""Import / Export Pydantic v2 schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


# ── Import ────────────────────────────────────────────────────────────────────

class FieldMapping(BaseModel):
    csv_column: str
    crm_field: str
    transform: str | None = None  # e.g. "lowercase", "phone_normalize"


class ImportValidateRequest(BaseModel):
    entity_type: str = Field(..., pattern="^(contacts|accounts|products)$")
    storage_key: str = Field(..., description="MinIO/S3 key of the uploaded CSV")
    has_header: bool = True


class ImportValidateResponse(BaseModel):
    columns: list[str]
    suggested_mapping: list[FieldMapping]
    preview_rows: list[dict[str, Any]]  # first 5 rows
    errors: list[str] = Field(default_factory=list)
    row_count: int


class ImportStartRequest(BaseModel):
    entity_type: str = Field(..., pattern="^(contacts|accounts|products)$")
    storage_key: str
    mapping: list[FieldMapping]
    has_header: bool = True
    on_duplicate: str = Field("skip", pattern="^(skip|update|error)$")


class ImportJobOut(BaseModel):
    job_id: str
    entity_type: str
    status: str
    total_rows: int
    processed_rows: int
    error_rows: int
    errors: list[dict[str, Any]] = Field(default_factory=list)
    created_at: datetime
    completed_at: datetime | None


# ── Export ────────────────────────────────────────────────────────────────────

class ExportFilters(BaseModel):
    created_after: datetime | None = None
    created_before: datetime | None = None
    owner_user_id: UUID | None = None
