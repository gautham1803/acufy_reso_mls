from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select

from app.core.auth.dependencies import get_current_user, CurrentUser, TenantDB, AuthUser
from app.models.user import User

router = APIRouter()


@router.get("/me")
async def whoami(user: CurrentUser = Depends(get_current_user), db: TenantDB = ...):
    """Return the current authenticated user (after backend verification/upsert)."""
    from sqlalchemy import select as _select
    db_user = None
    try:
        result = await db.execute(_select(User).where(User.id == user.user_id))
        db_user = result.scalar_one_or_none()
    except Exception:
        pass
    full_name = (db_user.full_name if db_user and db_user.full_name else None) or (user.email.split("@")[0] if user.email else user.sub)
    agent_type = getattr(db_user, "agent_type", None)
    return {
        "sub": user.sub,
        "email": user.email,
        "name": full_name,
        "full_name": full_name,
        "team_id": str(user.team_id),
        "role": user.role.value,
        "user_id": str(user.user_id),
        "id": str(user.user_id),
        "job_title": getattr(db_user, "job_title", None),
        "timezone": getattr(db_user, "timezone", "UTC"),
        "agent_type": agent_type.value if agent_type else None,
    }


class ProfileUpdate(BaseModel):
    full_name: str | None = None
    job_title: str | None = None
    timezone: str | None = None
    agent_type: str | None = None
    notify_approvals: bool | None = None
    notify_deals: bool | None = None
    notify_mentions: bool | None = None
    notify_calendar: bool | None = None


@router.patch("/me")
async def update_profile(payload: ProfileUpdate, user: AuthUser, db: TenantDB):
    """Update the authenticated user's profile fields."""
    result = await db.execute(select(User).where(User.id == user.user_id))
    db_user = result.scalar_one_or_none()

    if db_user:
        if payload.full_name is not None:
            db_user.full_name = payload.full_name
        for field in ("job_title", "timezone"):
            if getattr(payload, field, None) is not None and hasattr(db_user, field):
                setattr(db_user, field, getattr(payload, field))
        if payload.agent_type is not None and hasattr(db_user, "agent_type"):
            from app.models.user import AgentType
            try:
                db_user.agent_type = AgentType(payload.agent_type)
            except ValueError:
                pass
        await db.commit()
        await db.refresh(db_user)

    full_name = (db_user.full_name if db_user and db_user.full_name else None) or payload.full_name or ""
    agent_type = getattr(db_user, "agent_type", None)
    return {
        "sub": user.sub,
        "email": user.email,
        "name": full_name,
        "full_name": full_name,
        "team_id": str(user.team_id),
        "role": user.role.value,
        "user_id": str(user.user_id),
        "id": str(user.user_id),
        "job_title": payload.job_title,
        "timezone": payload.timezone,
        "agent_type": agent_type.value if agent_type else None,
    }
