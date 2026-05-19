"""Import/Export router."""
from __future__ import annotations

from fastapi import APIRouter, File, Query, UploadFile
from fastapi import status as http_status
from fastapi.responses import Response, StreamingResponse

from app.core.auth.dependencies import AuthUser, TenantDB
from app.core.redis import RedisClient
from app.schemas.imports import (
    ExportFilters,
    ImportJobOut,
    ImportStartRequest,
    ImportValidateRequest,
    ImportValidateResponse,
)
from app.services import imports as svc

router = APIRouter(tags=["Import/Export"])


@router.post("/import/validate", response_model=dict)
async def validate_import(
    entity_type: str = Query(...),
    file: UploadFile = File(...),
    user: AuthUser = ...,
):
    contents = await file.read()
    return await svc.validate_csv_simple(user.team_id, entity_type, contents)


@router.post("/import/start", response_model=dict, status_code=http_status.HTTP_200_OK)
async def start_import(
    entity_type: str = Query(...),
    file: UploadFile = File(...),
    db: TenantDB = ...,
    user: AuthUser = ...,
):
    """Direct synchronous CSV import — no queue required."""
    contents = await file.read()
    result = await svc.direct_import(db, user.team_id, user.user_id, entity_type, contents)
    return result


@router.get("/import/{job_id}/status", response_model=ImportJobOut)
async def import_status(job_id: str, redis: RedisClient, user: AuthUser):
    return await svc.get_import_status(redis, job_id)


@router.get("/export/contacts")
async def export_contacts(
    db: TenantDB,
    user: AuthUser,
    owner_user_id: str | None = Query(None),
):
    from uuid import UUID
    filters = ExportFilters(owner_user_id=UUID(owner_user_id) if owner_user_id else None)
    chunks = [c async for c in svc.export_contacts_csv(db, user.team_id, filters)]
    return Response(
        content=b"".join(chunks),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=contacts.csv"},
    )


@router.get("/export/accounts")
async def export_accounts(db: TenantDB, user: AuthUser):
    chunks = [c async for c in svc.export_accounts_csv(db, user.team_id, ExportFilters())]
    return Response(
        content=b"".join(chunks),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=accounts.csv"},
    )


@router.get("/export/deals")
async def export_deals(db: TenantDB, user: AuthUser):
    chunks = [c async for c in svc.export_deals_csv(db, user.team_id, ExportFilters())]
    return Response(
        content=b"".join(chunks),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=deals.csv"},
    )


@router.get("/export/activities")
async def export_activities(db: TenantDB, user: AuthUser):
    chunks = [c async for c in svc.export_activities_csv(db, user.team_id, ExportFilters())]
    return Response(
        content=b"".join(chunks),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=activities.csv"},
    )
