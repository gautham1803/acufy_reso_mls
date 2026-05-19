"""Documents router."""
from uuid import UUID

from fastapi import APIRouter
from fastapi import status as http_status

from app.core.auth.dependencies import AuthUser, TenantDB
from app.schemas.documents import DocumentOut, DocumentRegister, UploadUrlRequest, UploadUrlResponse
from app.services import documents as svc

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload-url", response_model=UploadUrlResponse, status_code=http_status.HTTP_201_CREATED)
async def get_upload_url(body: UploadUrlRequest, user: AuthUser):
    return await svc.generate_upload_url(user.team_id, user.user_id, body)


@router.post("", response_model=DocumentOut, status_code=http_status.HTTP_201_CREATED)
async def register_document(body: DocumentRegister, db: TenantDB, user: AuthUser):
    return await svc.register_document(db, user.team_id, user.user_id, body)


@router.get("/{document_id}", response_model=DocumentOut)
async def get_document(document_id: UUID, db: TenantDB, user: AuthUser):
    return await svc.get_document_with_url(db, user.team_id, document_id)


@router.delete("/{document_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_document(document_id: UUID, db: TenantDB, user: AuthUser):
    await svc.delete_document(db, user.team_id, user.user_id, document_id)
