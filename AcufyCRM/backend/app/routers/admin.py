"""Admin router — team, user, pipeline, and custom field management endpoints."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth.dependencies import AdminUser, AuthUser, ManagerUser, TenantDB
from app.models.user import UserRole
from app.schemas.admin import (
    AddTeamMember,
    CustomFieldCreate,
    CustomFieldOut,
    PipelineStageCreate,
    PipelineStageOut,
    TeamCreate,
    TeamOut,
    TeamUpdate,
    UserInvite,
    UserOut,
    UserRoleUpdate,
)
from app.services import admin as svc

router = APIRouter(tags=["admin"])


# ── Teams ─────────────────────────────────────────────────────────────────────
@router.post(
    "/teams",
    response_model=TeamOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new team",
)
async def create_team(
    payload: TeamCreate,
    _user: AdminUser,
    db: TenantDB,
) -> TeamOut:
    team = await svc.create_team(db, payload)
    return TeamOut.model_validate(team)


@router.get(
    "/teams/{team_id}",
    response_model=TeamOut,
    summary="Get team details",
)
async def get_team(
    team_id: UUID,
    _user: AuthUser,
    db: TenantDB,
) -> TeamOut:
    team = await svc.get_team(db, team_id)
    return TeamOut.model_validate(team)


@router.put(
    "/teams/{team_id}",
    response_model=TeamOut,
    summary="Update team settings",
)
async def update_team(
    team_id: UUID,
    payload: TeamUpdate,
    _user: ManagerUser,
    db: TenantDB,
) -> TeamOut:
    team = await svc.update_team(db, team_id, payload)
    return TeamOut.model_validate(team)


# ── Users ─────────────────────────────────────────────────────────────────────
@router.post(
    "/users/invite",
    status_code=status.HTTP_201_CREATED,
    summary="Invite a new user via Auth0 Management API",
)
async def invite_user(
    payload: UserInvite,
    user: AdminUser,
    db: TenantDB,
) -> dict:
    return await svc.invite_user(db, user.team_id, payload)


@router.get(
    "/users",
    response_model=list[UserOut],
    summary="List all users in the team",
)
async def list_users(
    _user: ManagerUser,
    db: TenantDB,
) -> list[UserOut]:
    users = await svc.list_users(db, _user.team_id)
    return [UserOut.model_validate(u) for u in users]


@router.put(
    "/users/{user_id}/role",
    response_model=UserOut,
    summary="Update a user's role (admin only)",
)
async def update_user_role(
    user_id: UUID,
    payload: UserRoleUpdate,
    acting_user: AdminUser,
    db: TenantDB,
) -> UserOut:
    updated = await svc.update_user_role(db, acting_user.team_id, user_id, payload)
    return UserOut.model_validate(updated)


@router.delete(
    "/users/{user_id}",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deactivate a user (admin only)",
)
async def deactivate_user(
    user_id: UUID,
    acting_user: AdminUser,
    db: TenantDB,
) -> None:
    await svc.deactivate_user(db, acting_user.team_id, user_id)


@router.post(
    "/teams/{team_id}/members",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Add an existing user to a team",
)
async def add_team_member(
    team_id: UUID,
    payload: AddTeamMember,
    _user: AdminUser,
    db: TenantDB,
) -> UserOut:
    member = await svc.add_team_member(db, team_id, payload)
    return UserOut.model_validate(member)


# ── Pipeline stages ───────────────────────────────────────────────────────────
@router.post(
    "/pipeline/stages",
    response_model=PipelineStageOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a pipeline stage",
)
async def create_pipeline_stage(
    payload: PipelineStageCreate,
    user: ManagerUser,
    db: TenantDB,
) -> PipelineStageOut:
    stage = await svc.create_pipeline_stage(db, user.team_id, payload)
    return PipelineStageOut.model_validate(stage)


@router.delete(
    "/pipeline/stages/{stage_id}",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a pipeline stage (only if no active deals)",
)
async def delete_pipeline_stage(
    stage_id: UUID,
    user: AdminUser,
    db: TenantDB,
) -> None:
    await svc.delete_pipeline_stage(db, user.team_id, stage_id)


# ── Custom fields ─────────────────────────────────────────────────────────────
@router.post(
    "/custom-fields",
    response_model=CustomFieldOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a custom field definition",
)
async def create_custom_field(
    payload: CustomFieldCreate,
    user: ManagerUser,
    db: TenantDB,
) -> CustomFieldOut:
    field = await svc.create_custom_field(db, user.team_id, payload)
    return CustomFieldOut.model_validate(field)


@router.delete(
    "/custom-fields/{field_id}",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a custom field definition",
)
async def delete_custom_field(
    field_id: UUID,
    user: AdminUser,
    db: TenantDB,
) -> None:
    await svc.delete_custom_field(db, user.team_id, field_id)
