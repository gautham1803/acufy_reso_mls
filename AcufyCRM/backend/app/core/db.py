"""Async SQLAlchemy engine, session factory, and declarative Base (psycopg3)."""
from __future__ import annotations

from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from typing import Annotated, Any
from urllib.parse import quote_plus
from uuid import UUID, uuid4

from sqlalchemy import DateTime, MetaData, text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.core.config import settings


def _normalise_db_url(url: str) -> str:
    """Ensure we always use psycopg (v3) driver — strips asyncpg if present."""
    url = url.replace("+asyncpg", "").replace("+psycopg", "")
    # Re-add psycopg driver
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    elif url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif not url.startswith("postgresql+psycopg"):
        url = "postgresql+psycopg://" + url.split("://", 1)[-1]
    return url


_db_url = _normalise_db_url(str(settings.database_url))

# ── Engine ────────────────────────────────────────────────────────────────────
# search_path=crm,public ensures enum types and unqualified references resolve
# to the crm schema first, with public as fallback for uuid-ossp, vector, etc.
engine = create_async_engine(
    _db_url,
    pool_size=settings.db_pool_size,
    max_overflow=settings.db_max_overflow,
    echo=settings.db_echo,
    pool_pre_ping=True,
    pool_recycle=3600,
    connect_args={"options": "-csearch_path=crm,public"},
)

# ── Session factory ───────────────────────────────────────────────────────────
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

# ── Re-usable column type aliases ─────────────────────────────────────────────
UUIDPrimaryKey = Annotated[
    UUID,
    mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4),
]

TimestampCreated = Annotated[
    datetime,
    mapped_column(
        DateTime(timezone=True),
        server_default=text("CURRENT_TIMESTAMP"),
        nullable=False,
    ),
]

TimestampUpdated = Annotated[
    datetime,
    mapped_column(
        DateTime(timezone=True),
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    ),
]


# ── Declarative Base ─────────────────────────────────────────────────────────
# All CRM models live in the 'crm' schema, keeping them separate from
# AcufyHomes tables in 'public'. ForeignKey("teams.id") resolves automatically.
class Base(DeclarativeBase):
    metadata = MetaData(schema="crm")


# ── FastAPI dependencies ──────────────────────────────────────────────────────
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield a plain session (no RLS). Used for auth bootstrap."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# ── MLS read-only connection (lazy init) ─────────────────────────────────────
_mls_engine: Any = None
_MLSSessionLocal: Any = None


def _ensure_mls_engine() -> async_sessionmaker:
    global _mls_engine, _MLSSessionLocal
    if _MLSSessionLocal is None:
        if not settings.mls_db_username or not settings.mls_db_password:
            raise RuntimeError("MLS_DB_USERNAME / MLS_DB_PASSWORD not configured in .env")
        mls_url = (
            f"postgresql+psycopg://{quote_plus(settings.mls_db_username)}"
            f":{quote_plus(settings.mls_db_password)}"
            f"@{settings.mls_db_host}:{settings.mls_db_port}/{settings.mls_db_name}"
        )
        _mls_engine = create_async_engine(
            mls_url,
            pool_size=3,
            max_overflow=2,
            pool_pre_ping=True,
            pool_recycle=300,
            echo=False,
            connect_args={"sslmode": "require"},
        )
        _MLSSessionLocal = async_sessionmaker(
            _mls_engine, class_=AsyncSession, expire_on_commit=False, autoflush=False
        )
    return _MLSSessionLocal


async def get_mls_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield a read-only session to the shared MLS database (RESO data)."""
    factory = _ensure_mls_engine()
    async with factory() as session:
        try:
            yield session
        finally:
            await session.close()


async def get_tenant_db(team_id: UUID) -> AsyncGenerator[AsyncSession, None]:
    """Yield a session scoped to a team via PostgreSQL RLS.

    Sets ``app.current_team_id`` as a LOCAL transaction variable which is
    picked up by the RLS policy on every tenant table.
    """
    async with AsyncSessionLocal() as session:
        try:
            # PostgreSQL does not allow parameter placeholders inside SET LOCAL
            # statements in this context, so embed the validated UUID literal
            # directly. `team_id` is a UUID instance validated upstream.
            await session.execute(
                text(f"SET LOCAL app.current_team_id = '{team_id}'")
            )
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

