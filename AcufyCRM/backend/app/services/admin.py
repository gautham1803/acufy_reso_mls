"""Admin service — business logic for team, user, pipeline, and custom field management."""
from __future__ import annotations

from uuid import UUID

import httpx
import structlog
from fastapi import HTTPException, status
from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.custom_field import CustomField
from app.models.deal import Deal, DealStage
from app.models.team import Team
from app.models.user import User, UserRole
from app.schemas.admin import (
    AddTeamMember,
    CustomFieldCreate,
    PipelineStageCreate,
    TeamCreate,
    TeamUpdate,
    UserInvite,
    UserRoleUpdate,
)
from app.providers.factory import get_email_provider

logger: structlog.BoundLogger = structlog.get_logger(__name__)


# ── Auth0 Management API token cache ─────────────────────────────────────────
_mgmt_token: str | None = None
_mgmt_token_expires_at: float = 0.0


async def _get_mgmt_token() -> str:
    """Fetch a cached Auth0 Management API access token (client credentials)."""
    import time

    global _mgmt_token, _mgmt_token_expires_at  # noqa: PLW0603

    if _mgmt_token and time.monotonic() < _mgmt_token_expires_at - 30:
        return _mgmt_token

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            f"https://{settings.auth0_domain}/oauth/token",
            json={
                "grant_type": "client_credentials",
                "client_id": settings.auth0_mgmt_client_id,
                "client_secret": settings.auth0_mgmt_client_secret,
                "audience": f"https://{settings.auth0_domain}/api/v2/",
            },
        )
        resp.raise_for_status()
        data = resp.json()

    _mgmt_token = data["access_token"]
    _mgmt_token_expires_at = time.monotonic() + data.get("expires_in", 86400)
    return _mgmt_token  # type: ignore[return-value]


# ── Teams ─────────────────────────────────────────────────────────────────────
async def create_team(db: AsyncSession, payload: TeamCreate) -> Team:
    team = Team(**payload.model_dump())
    db.add(team)
    await db.commit()
    await db.refresh(team)
    logger.info("admin.team_created", team_id=str(team.id), name=team.name)
    return team


async def get_team(db: AsyncSession, team_id: UUID) -> Team:
    result = await db.execute(select(Team).where(Team.id == team_id))
    team = result.scalar_one_or_none()
    if team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    return team


async def update_team(db: AsyncSession, team_id: UUID, payload: TeamUpdate) -> Team:
    team = await get_team(db, team_id)
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(team, field, value)
    await db.commit()
    await db.refresh(team)
    return team


# ── Users ─────────────────────────────────────────────────────────────────────
async def invite_user(db: AsyncSession, team_id: UUID, payload: UserInvite) -> dict:
    """Create user record in DB. If Auth0 Management API is configured, also provisions in Auth0."""
    # Check if Auth0 Management credentials are configured
    has_mgmt_api = bool(settings.auth0_mgmt_client_id and settings.auth0_mgmt_client_secret)

    # Check for duplicate in local DB first
    existing = await db.execute(select(User).where(User.email == payload.email, User.team_id == team_id))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User with this email already exists in this team")

    invite_url: str | None = None
    auth0_user_id: str = f"local|{payload.email}"

    if has_mgmt_api:
        try:
            token = await _get_mgmt_token()
            async with httpx.AsyncClient(timeout=15.0) as client:
                create_resp = await client.post(
                    f"https://{settings.auth0_domain}/api/v2/users",
                    headers={"Authorization": f"Bearer {token}"},
                    json={
                        "email": payload.email,
                        "name": payload.full_name,
                        "connection": "Username-Password-Authentication",
                        "password": _generate_temp_password(),
                        "email_verified": False,
                        "app_metadata": {"team_id": str(team_id), "role": payload.role.value},
                    },
                )
                if create_resp.status_code == 409:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists in Auth0")
                create_resp.raise_for_status()
                auth0_user = create_resp.json()
                auth0_user_id = auth0_user["user_id"]

                reset_resp = await client.post(
                    f"https://{settings.auth0_domain}/api/v2/tickets/password-change",
                    headers={"Authorization": f"Bearer {token}"},
                    json={
                        "user_id": auth0_user_id,
                        "result_url": "https://app.acufy.local/login",
                        "ttl_sec": 604800,
                        "mark_email_as_verified": True,
                    },
                )
                reset_resp.raise_for_status()
                invite_url = reset_resp.json().get("ticket")
        except HTTPException:
            raise
        except Exception as exc:
            logger.warning("admin.auth0_invite_failed", error=str(exc), email=payload.email)
            # Fall through to local-only creation

    # Always create/upsert user record in local DB
    new_user = User(
        auth0_sub=auth0_user_id,
        team_id=team_id,
        email=payload.email,
        full_name=payload.full_name,
        role=payload.role,
        is_active=False,  # Inactive until they log in for the first time
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    logger.info("admin.user_invited", email=payload.email, team_id=str(team_id), auth0_id=auth0_user_id)

    # Try to send invite email (non-blocking)
    email_sent = False
    email_error: str | None = None
    try:
        provider = get_email_provider()
        invite_body = (
            f"<p>You've been invited to join the team on Acufy CRM.</p>"
            + (f'<p>Click <a href="{invite_url}">here</a> to set your password and sign in.</p>' if invite_url else "<p>Contact your admin to get access set up.</p>")
        )
        await provider.send_email(
            payload.email,
            "You've been invited to join Acufy CRM",
            invite_body,
            body_text=f"You've been invited. {invite_url or 'Contact your admin for access.'}",
            team_id=team_id,
            idempotency_key=auth0_user_id,
        )
        email_sent = True
    except Exception as exc:
        email_error = str(exc)
        logger.warning("admin.invite_email_failed", email=payload.email, error=email_error)

    note = "User created in DB."
    if invite_url:
        note += " Auth0 invite sent."
    if email_sent:
        note += " Invite email delivered."
    elif email_error:
        note += f" Email not sent: {email_error[:120]}"
    else:
        note += " Email provider not configured — share access manually."

    return {
        "user_id": str(new_user.id),
        "auth0_user_id": auth0_user_id,
        "email": payload.email,
        "invite_url": invite_url,
        "email_sent": email_sent,
        "note": note,
    }


def _generate_temp_password() -> str:
    """Generate a cryptographically secure temporary password."""
    import secrets
    import string

    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return "".join(secrets.choice(alphabet) for _ in range(24))


async def list_users(db: AsyncSession, team_id: UUID) -> list[User]:
    result = await db.execute(
        select(User).where(User.team_id == team_id).order_by(User.created_at)
    )
    return list(result.scalars().all())


async def update_user_role(
    db: AsyncSession, team_id: UUID, user_id: UUID, payload: UserRoleUpdate
) -> User:
    result = await db.execute(
        select(User).where(User.id == user_id, User.team_id == team_id)
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.role = payload.role
    await db.commit()
    await db.refresh(user)
    return user


async def deactivate_user(db: AsyncSession, team_id: UUID, user_id: UUID) -> None:
    """Soft-deactivate a user (sets is_active=False). Does not delete from Auth0."""
    result = await db.execute(
        select(User).where(User.id == user_id, User.team_id == team_id)
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.is_active = False
    await db.commit()


async def add_team_member(db: AsyncSession, team_id: UUID, payload: AddTeamMember) -> User:
    """Assign an existing user to a team (update team_id + role)."""
    result = await db.execute(select(User).where(User.id == payload.user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.team_id = team_id
    user.role = payload.role
    await db.commit()
    await db.refresh(user)
    return user


# ── Pipeline stages ───────────────────────────────────────────────────────────
async def create_pipeline_stage(
    db: AsyncSession, team_id: UUID, payload: PipelineStageCreate
) -> DealStage:
    stage = DealStage(team_id=team_id, **payload.model_dump())
    db.add(stage)
    await db.commit()
    await db.refresh(stage)
    return stage


async def delete_pipeline_stage(db: AsyncSession, team_id: UUID, stage_id: UUID) -> None:
    result = await db.execute(
        select(DealStage).where(DealStage.id == stage_id, DealStage.team_id == team_id)
    )
    stage = result.scalar_one_or_none()
    if stage is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stage not found")

    # Block deletion if any active deals reference this stage
    has_deals = await db.scalar(
        select(exists().where(Deal.stage_id == stage_id, Deal.deleted_at.is_(None)))
    )
    if has_deals:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a pipeline stage that has active deals",
        )
    await db.delete(stage)
    await db.commit()


# ── Custom fields ─────────────────────────────────────────────────────────────
async def create_custom_field(
    db: AsyncSession, team_id: UUID, payload: CustomFieldCreate
) -> CustomField:
    field = CustomField(team_id=team_id, **payload.model_dump())
    db.add(field)
    await db.commit()
    await db.refresh(field)
    return field


async def delete_custom_field(db: AsyncSession, team_id: UUID, field_id: UUID) -> None:
    result = await db.execute(
        select(CustomField).where(
            CustomField.id == field_id, CustomField.team_id == team_id
        )
    )
    field = result.scalar_one_or_none()
    if field is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Custom field not found"
        )
    await db.delete(field)
    await db.commit()
