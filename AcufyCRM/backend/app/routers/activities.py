"""Activities router."""
from uuid import UUID

from fastapi import APIRouter, Query
from fastapi import status as http_status

from app.core.auth.dependencies import AuthUser, TenantDB
from app.schemas.activities import ActivityCreate, ActivityOut, ActivityUpdate
from app.schemas.common import Page
from app.services import activities as svc

router = APIRouter(prefix="/activities", tags=["Activities"])


@router.get("", response_model=Page[ActivityOut])
async def list_activities(
    db: TenantDB,
    user: AuthUser,
    cursor: str | None = Query(None),
    limit: int = Query(50),
    sort_by: str = Query("occurred_at"),
    sort_dir: str = Query("desc"),
    contact_id: UUID | None = Query(None),
    account_id: UUID | None = Query(None),
    deal_id: UUID | None = Query(None),
    activity_type: str | None = Query(None, alias="type"),
):
    result = await svc.list_activities(
        db, user.team_id,
        cursor=cursor, limit=limit, sort_by=sort_by, sort_dir=sort_dir,
        contact_id=contact_id, account_id=account_id,
        deal_id=deal_id, activity_type=activity_type,
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.post("", response_model=ActivityOut, status_code=http_status.HTTP_201_CREATED)
async def create_activity(body: ActivityCreate, db: TenantDB, user: AuthUser):
    return await svc.create_activity(db, user.team_id, user.user_id, body)


@router.get("/{activity_id}", response_model=ActivityOut)
async def get_activity(activity_id: UUID, db: TenantDB, user: AuthUser):
    return await svc.get_activity(db, user.team_id, activity_id)


@router.put("/{activity_id}", response_model=ActivityOut)
async def update_activity(activity_id: UUID, body: ActivityUpdate, db: TenantDB, user: AuthUser):
    return await svc.update_activity(db, user.team_id, user.user_id, activity_id, body)


@router.delete("/{activity_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_activity(activity_id: UUID, db: TenantDB, user: AuthUser):
    await svc.delete_activity(db, user.team_id, activity_id)
