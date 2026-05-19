"""Notifications router — CRUD for user notifications with real-time support."""
from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.auth.dependencies import AuthUser, TenantDB

router = APIRouter(prefix="/notifications", tags=["Notifications"])


class NotificationOut(BaseModel):
    id: str
    title: str
    body: str | None = None
    type: str = "info"
    priority: str = "normal"
    contact_id: str | None = None
    metadata: dict = {}
    read: bool = False
    created_at: str


class MarkReadPayload(BaseModel):
    ids: list[str] | None = None  # None = mark all


@router.get("", response_model=list[NotificationOut])
async def list_notifications(user: AuthUser, db: TenantDB):
    """Return in-app notifications. Returns empty list if table does not exist yet."""
    try:
        from app.models.notification import Notification  # type: ignore[attr-defined]
        result = await db.execute(
            select(Notification)
            .where(Notification.team_id == user.team_id, Notification.user_id == user.user_id)
            .order_by(Notification.created_at.desc())
            .limit(50)
        )
        rows = result.scalars().all()
        return [
            NotificationOut(
                id=str(r.id),
                title=r.title,
                body=r.body,
                type=getattr(r, "notification_type", "info"),
                priority=getattr(r, "priority", "normal"),
                contact_id=str(r.contact_id) if getattr(r, "contact_id", None) else None,
                metadata=getattr(r, "metadata_", {}) or {},
                read=r.read,
                created_at=r.created_at.isoformat(),
            )
            for r in rows
        ]
    except Exception:
        return []


@router.post("/{notification_id}/read", status_code=204)
async def mark_notification_read(notification_id: UUID, user: AuthUser, db: TenantDB):
    try:
        from app.models.notification import Notification  # type: ignore[attr-defined]
        await db.execute(
            update(Notification)
            .where(Notification.id == notification_id, Notification.user_id == user.user_id)
            .values(read=True)
        )
        await db.commit()
    except Exception:
        pass


@router.post("/read-all", status_code=204)
async def mark_all_read(user: AuthUser, db: TenantDB):
    try:
        from app.models.notification import Notification  # type: ignore[attr-defined]
        await db.execute(
            update(Notification)
            .where(Notification.user_id == user.user_id)
            .values(read=True)
        )
        await db.commit()
    except Exception:
        pass
