"""Products router."""
from uuid import UUID

from fastapi import APIRouter, Query
from fastapi import status as http_status

from app.core.auth.dependencies import AuthUser, ManagerUser, TenantDB
from app.schemas.common import Page
from app.schemas.products import ProductCreate, ProductOut, ProductUpdate
from app.services import products as svc

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=Page[ProductOut])
async def list_products(
    db: TenantDB,
    user: AuthUser,
    cursor: str | None = Query(None),
    limit: int = Query(50),
    sort_by: str = Query("name"),
    sort_dir: str = Query("asc"),
    is_active: bool | None = Query(None),
    q: str | None = Query(None),
):
    result = await svc.list_products(
        db, user.team_id,
        cursor=cursor, limit=limit, sort_by=sort_by, sort_dir=sort_dir,
        is_active=is_active, q=q,
    )
    return Page(items=result.items, next_cursor=result.next_cursor,
                has_more=result.has_more, limit=limit)


@router.post("", response_model=ProductOut, status_code=http_status.HTTP_201_CREATED)
async def create_product(body: ProductCreate, db: TenantDB, user: AuthUser):
    return await svc.create_product(db, user.team_id, user.user_id, body)


@router.get("/{product_id}", response_model=ProductOut)
async def get_product(product_id: UUID, db: TenantDB, user: AuthUser):
    return await svc.get_product(db, user.team_id, product_id)


@router.put("/{product_id}", response_model=ProductOut)
async def update_product(product_id: UUID, body: ProductUpdate, db: TenantDB, user: AuthUser):
    return await svc.update_product(db, user.team_id, user.user_id, product_id, body)


@router.delete("/{product_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: UUID, db: TenantDB, user: ManagerUser):
    await svc.delete_product(db, user.team_id, user.user_id, product_id)
