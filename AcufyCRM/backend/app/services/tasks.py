"""Task service."""
from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import write_audit
from app.core.pagination import PageResult, clamp_limit, encode_cursor
from app.models.task import Task
from app.schemas.tasks import TaskCreate, TaskUpdate


def _base_q(team_id: UUID):
    return select(Task).where(Task.team_id == team_id, Task.deleted_at.is_(None))


async def list_tasks(
    session: AsyncSession,
    team_id: UUID,
    *,
    cursor: str | None,
    limit: int,
    sort_by: str,
    sort_dir: str,
    assigned_to: UUID | None,
    deal_id: UUID | None,
    contact_id: UUID | None,
    overdue: bool | None,
    due_before: datetime | None,
) -> PageResult:
    from app.core.pagination import decode_cursor
    from sqlalchemy import or_
    limit = clamp_limit(limit)
    col = getattr(Task, sort_by, None) or Task.due_at
    order = col.desc() if sort_dir == "desc" else col.asc()
    stmt = _base_q(team_id)
    if assigned_to:
        stmt = stmt.where(Task.assigned_to == assigned_to)
    if deal_id:
        stmt = stmt.where(Task.deal_id == deal_id)
    if contact_id:
        stmt = stmt.where(Task.contact_id == contact_id)
    if overdue:
        stmt = stmt.where(Task.due_at < datetime.now(UTC), Task.completed_at.is_(None))
    if due_before:
        stmt = stmt.where(Task.due_at <= due_before)
    if cursor:
        sort_val, last_id = decode_cursor(cursor)
        if sort_dir == "desc":
            stmt = stmt.where(or_(col < sort_val, (col == sort_val) & (Task.id < last_id)))
        else:
            stmt = stmt.where(or_(col > sort_val, (col == sort_val) & (Task.id > last_id)))
    stmt = stmt.order_by(order, Task.id).limit(limit + 1)
    rows = (await session.execute(stmt)).scalars().all()
    has_more = len(rows) > limit
    page = list(rows[:limit])
    next_cursor = encode_cursor(getattr(page[-1], sort_by, page[-1].due_at), page[-1].id) if has_more and page else None
    return PageResult(items=page, next_cursor=next_cursor, has_more=has_more)


async def create_task(
    session: AsyncSession, team_id: UUID, user_id: UUID, data: TaskCreate
) -> Task:
    task = Task(team_id=team_id, created_by=user_id, **data.model_dump())
    session.add(task)
    await session.flush()
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="task",
                      entity_id=task.id, action="create", new_value=data.model_dump(mode="json"))
    await session.commit()
    await session.refresh(task)
    return task


async def get_task(session: AsyncSession, team_id: UUID, task_id: UUID) -> Task:
    t = (await session.execute(_base_q(team_id).where(Task.id == task_id))).scalar_one_or_none()
    if t is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Task not found")
    return t


async def update_task(
    session: AsyncSession, team_id: UUID, user_id: UUID, task_id: UUID, data: TaskUpdate
) -> Task:
    task = await get_task(session, team_id, task_id)
    for f, v in data.model_dump(exclude_unset=True).items():
        setattr(task, f, v)
    task.updated_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="task",
                      entity_id=task.id, action="update", new_value=data.model_dump(exclude_unset=True, mode="json"))
    await session.commit()
    await session.refresh(task)
    return task


async def complete_task(
    session: AsyncSession, team_id: UUID, user_id: UUID, task_id: UUID
) -> Task:
    task = await get_task(session, team_id, task_id)
    if task.completed_at:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Task already completed")
    task.completed_at = datetime.now(UTC)
    task.updated_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="task",
                      entity_id=task.id, action="complete")
    await session.commit()
    await session.refresh(task)
    return task


async def uncomplete_task(
    session: AsyncSession, team_id: UUID, user_id: UUID, task_id: UUID
) -> Task:
    task = await get_task(session, team_id, task_id)
    if not task.completed_at:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Task is not completed")
    task.completed_at = None
    task.updated_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="task",
                      entity_id=task.id, action="uncomplete")
    await session.commit()
    await session.refresh(task)
    return task


async def delete_task(
    session: AsyncSession, team_id: UUID, user_id: UUID, task_id: UUID
) -> None:
    task = await get_task(session, team_id, task_id)
    task.deleted_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="task",
                      entity_id=task.id, action="delete")
    await session.commit()
