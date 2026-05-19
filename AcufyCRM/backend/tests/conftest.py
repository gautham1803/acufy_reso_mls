"""pytest configuration and shared fixtures (testcontainers)."""
from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator, Generator
from typing import Any

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

# ── Event loop ────────────────────────────────────────────────────────────────
@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Session-scoped event loop for async tests."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# ── Test database (testcontainers) ───────────────────────────────────────────
@pytest.fixture(scope="session")
def postgres_container() -> Generator[Any, None, None]:
    """Start a real PostgreSQL container for integration tests."""
    try:
        from testcontainers.postgres import PostgresContainer

        with PostgresContainer("pgvector/pgvector:pg16") as pg:
            yield pg
    except ImportError:
        pytest.skip("testcontainers not installed — skipping integration tests")


@pytest.fixture(scope="session")
def db_url(postgres_container: Any) -> str:
    """Async database URL for the test container."""
    url: str = postgres_container.get_connection_url()
    return url.replace("postgresql://", "postgresql+asyncpg://")


@pytest_asyncio.fixture(scope="session")
async def db_engine(db_url: str) -> AsyncGenerator[Any, None]:
    """Create async engine and run migrations against the test container."""
    from alembic import command
    from alembic.config import Config

    # Run Alembic migrations
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", db_url.replace("+asyncpg", ""))
    command.upgrade(alembic_cfg, "head")

    engine = create_async_engine(db_url, echo=False)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine: Any) -> AsyncGenerator[AsyncSession, None]:
    """Yield a transactional test session that rolls back after each test."""
    session_factory = async_sessionmaker(db_engine, expire_on_commit=False)
    async with session_factory() as session:
        async with session.begin():
            yield session
            await session.rollback()


# ── HTTP client ───────────────────────────────────────────────────────────────
@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """AsyncClient pointed at the FastAPI test app."""
    from app.main import app

    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


# ── Stub messaging ────────────────────────────────────────────────────────────
@pytest.fixture
def stub_messaging() -> Any:
    """Return a fresh StubMessagingProvider for each test."""
    from app.providers.messaging.stub import StubMessagingProvider

    provider = StubMessagingProvider()
    provider.clear()
    return provider
