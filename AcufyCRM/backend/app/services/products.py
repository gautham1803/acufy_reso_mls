"""Product service — CRUD + search."""
from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import write_audit
from app.core.pagination import PageResult, clamp_limit, encode_cursor
from app.models.product import Product
from app.schemas.products import ProductCreate, ProductUpdate


def _base_q(team_id: UUID):
    return select(Product).where(Product.team_id == team_id, Product.deleted_at.is_(None))


async def list_products(
    session: AsyncSession, team_id: UUID, *, cursor: str | None, limit: int,
    sort_by: str, sort_dir: str, is_active: bool | None, q: str | None,
) -> PageResult:
    from app.core.pagination import decode_cursor
    limit = clamp_limit(limit)
    col = getattr(Product, sort_by, None) or Product.created_at
    order = col.desc() if sort_dir == "desc" else col.asc()
    stmt = _base_q(team_id)
    if is_active is not None:
        stmt = stmt.where(Product.is_active == is_active)
    if q:
        stmt = stmt.where(or_(Product.name.ilike(f"%{q}%"), Product.sku.ilike(f"%{q}%")))
    if cursor:
        sort_val, last_id = decode_cursor(cursor)
        if sort_dir == "desc":
            stmt = stmt.where(or_(col < sort_val, (col == sort_val) & (Product.id < last_id)))
        else:
            stmt = stmt.where(or_(col > sort_val, (col == sort_val) & (Product.id > last_id)))
    stmt = stmt.order_by(order, Product.id).limit(limit + 1)
    rows = (await session.execute(stmt)).scalars().all()
    has_more = len(rows) > limit
    page = list(rows[:limit])
    next_cursor = encode_cursor(getattr(page[-1], sort_by, page[-1].created_at), page[-1].id) if has_more and page else None
    return PageResult(items=page, next_cursor=next_cursor, has_more=has_more)


async def create_product(session: AsyncSession, team_id: UUID, user_id: UUID, data: ProductCreate) -> Product:
    prod = Product(team_id=team_id, **data.model_dump())
    session.add(prod)
    await session.flush()
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="product",
                      entity_id=prod.id, action="create", new_value=data.model_dump(mode="json"))
    await session.commit()
    await session.refresh(prod)
    return prod


async def get_product(session: AsyncSession, team_id: UUID, product_id: UUID) -> Product:
    p = (await session.execute(_base_q(team_id).where(Product.id == product_id))).scalar_one_or_none()
    if p is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Product not found")
    return p


async def update_product(session: AsyncSession, team_id: UUID, user_id: UUID,
                         product_id: UUID, data: ProductUpdate) -> Product:
    prod = await get_product(session, team_id, product_id)
    for f, v in data.model_dump(exclude_unset=True).items():
        setattr(prod, f, v)
    prod.updated_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="product",
                      entity_id=prod.id, action="update", new_value=data.model_dump(exclude_unset=True, mode="json"))
    await session.commit()
    await session.refresh(prod)
    return prod


async def delete_product(session: AsyncSession, team_id: UUID, user_id: UUID, product_id: UUID) -> None:
    prod = await get_product(session, team_id, product_id)
    prod.deleted_at = datetime.now(UTC)
    await write_audit(session, team_id=team_id, user_id=user_id, entity_type="product",
                      entity_id=prod.id, action="delete")
    await session.commit()
