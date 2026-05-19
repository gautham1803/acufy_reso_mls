"""Tasks router."""
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Query
from fastapi import status as http_status

from app.core.auth.dependencies import AuthUser, ManagerUser, TenantDB
from app.schemas.common import Page
from app.schemas.tasks import TaskCreate, TaskOut, TaskUpdate
from app.services import tasks as svc

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("", response_model=Page[TaskOut])
async def list_tasks(
    db: TenantDB,
    user: AuthUser,
    cursor: str | None = Query(None),
    limit: int = Query(50),
    sort_by: str = Query("due_at"),
    sort_dir: str = Query("asc"),
    assigned_to: UUID | None = Query(None),
    deal_id: UUID | None = Query(None),
    contact_id: UUID | None = Query(None),
    overdue: bool | None = Query(None),
    due_before: datetime | None = Query(None),
):
    result = await svc.list_tasks(
        db, user.team_id,
        cursor=cursor, limit=limit, sort_by=sort_by, sort_dir=sort_dir,
        assigned_to=assigned_to, deal_id=deal_id, contact_id=contact_id,
        overdue=overdue, due_before=due_before,
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.post("", response_model=TaskOut, status_code=http_status.HTTP_201_CREATED)
async def create_task(body: TaskCreate, db: TenantDB, user: AuthUser):
    return await svc.create_task(db, user.team_id, user.user_id, body)


@router.get("/{task_id}", response_model=TaskOut)
async def get_task(task_id: UUID, db: TenantDB, user: AuthUser):
    return await svc.get_task(db, user.team_id, task_id)


@router.put("/{task_id}", response_model=TaskOut)
async def update_task(task_id: UUID, body: TaskUpdate, db: TenantDB, user: AuthUser):
    return await svc.update_task(db, user.team_id, user.user_id, task_id, body)


@router.delete("/{task_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: UUID, db: TenantDB, user: ManagerUser):
    await svc.delete_task(db, user.team_id, user.user_id, task_id)


@router.post("/{task_id}/complete", response_model=TaskOut)
async def complete_task(task_id: UUID, db: TenantDB, user: AuthUser):
    return await svc.complete_task(db, user.team_id, user.user_id, task_id)


@router.post("/{task_id}/uncomplete", response_model=TaskOut)
async def uncomplete_task(task_id: UUID, db: TenantDB, user: AuthUser):
    return await svc.uncomplete_task(db, user.team_id, user.user_id, task_id)
