"""Accounts router."""
from uuid import UUID

from fastapi import APIRouter, Query
from fastapi import status as http_status

from app.core.auth.dependencies import AuthUser, ManagerUser, TenantDB
from app.schemas.accounts import AccountCreate, AccountMergeRequest, AccountOut, AccountUpdate
from app.schemas.activities import ActivityOut
from app.schemas.common import Page
from app.schemas.contacts import ContactOut
from app.schemas.deals import DealOut
from app.services import accounts as svc

router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.get("", response_model=Page[AccountOut])
async def list_accounts(
    db: TenantDB,
    user: AuthUser,
    cursor: str | None = Query(None),
    limit: int = Query(50),
    sort_by: str = Query("created_at"),
    sort_dir: str = Query("desc"),
    industry: str | None = Query(None),
    owner_user_id: UUID | None = Query(None),
    q: str | None = Query(None),
):
    result = await svc.list_accounts(
        db, user.team_id,
        cursor=cursor, limit=limit, sort_by=sort_by, sort_dir=sort_dir,
        industry=industry, owner_user_id=owner_user_id, q=q,
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.post("", response_model=AccountOut, status_code=http_status.HTTP_201_CREATED)
async def create_account(body: AccountCreate, db: TenantDB, user: AuthUser):
    return await svc.create_account(db, user.team_id, user.user_id, body)


@router.get("/{account_id}", response_model=AccountOut)
async def get_account(account_id: UUID, db: TenantDB, user: AuthUser):
    return await svc.get_account(db, user.team_id, account_id)


@router.put("/{account_id}", response_model=AccountOut)
async def update_account(account_id: UUID, body: AccountUpdate, db: TenantDB, user: AuthUser):
    return await svc.update_account(db, user.team_id, user.user_id, account_id, body)


@router.delete("/{account_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_account(account_id: UUID, db: TenantDB, user: ManagerUser):
    await svc.delete_account(db, user.team_id, user.user_id, account_id)


@router.get("/{account_id}/contacts", response_model=Page[ContactOut])
async def account_contacts(
    account_id: UUID,
    db: TenantDB,
    user: AuthUser,
    cursor: str | None = Query(None),
    limit: int = Query(50),
):
    result = await svc.get_account_contacts(
        db, user.team_id, account_id, cursor=cursor, limit=limit,
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.get("/{account_id}/deals", response_model=Page[DealOut])
async def account_deals(
    account_id: UUID,
    db: TenantDB,
    user: AuthUser,
    cursor: str | None = Query(None),
    limit: int = Query(50),
):
    result = await svc.get_account_deals(
        db, user.team_id, account_id, cursor=cursor, limit=limit,
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.get("/{account_id}/activities", response_model=Page[ActivityOut])
async def account_activities(
    account_id: UUID,
    db: TenantDB,
    user: AuthUser,
    cursor: str | None = Query(None),
    limit: int = Query(50),
):
    result = await svc.get_account_activities(
        db, user.team_id, account_id, cursor=cursor, limit=limit,
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.post("/{account_id}/merge/{other_id}", response_model=AccountOut)
async def merge_accounts(
    account_id: UUID,
    other_id: UUID,
    body: AccountMergeRequest,
    db: TenantDB,
    user: ManagerUser,
):
    return await svc.merge_accounts(db, user.team_id, user.user_id, account_id, other_id, body)
