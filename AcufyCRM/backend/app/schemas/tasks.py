"""Task Pydantic v2 schemas."""
from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.task import TaskPriority


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: str | None = None
    due_at: datetime
    contact_id: UUID | None = None
    deal_id: UUID | None = None
    account_id: UUID | None = None
    assigned_to: UUID
    priority: TaskPriority = TaskPriority.medium
    is_ai_proposed: bool = False


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    due_at: datetime | None = None
    contact_id: UUID | None = None
    deal_id: UUID | None = None
    account_id: UUID | None = None
    assigned_to: UUID | None = None
    priority: TaskPriority | None = None


class TaskOut(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    team_id: UUID
    title: str
    description: str | None
    due_at: datetime
    contact_id: UUID | None
    deal_id: UUID | None
    account_id: UUID | None
    assigned_to: UUID
    created_by: UUID
    is_ai_proposed: bool
    completed_at: datetime | None
    priority: TaskPriority
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
