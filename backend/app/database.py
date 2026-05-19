from urllib.parse import quote_plus

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

# ──── MLS Database (Read-Only) ────
# Build URL with URL-encoded credentials to handle special chars (e.g. @ in password)
_mls_url = (
    f"postgresql+asyncpg://{quote_plus(settings.mls_db_username)}"
    f":{quote_plus(settings.mls_db_password)}"
    f"@{settings.mls_db_host}:{settings.mls_db_port}/{settings.mls_db_name}"
)

mls_engine = create_async_engine(
    _mls_url,
    pool_size=10,
    max_overflow=5,
    pool_pre_ping=True,
    pool_recycle=300,       # recycle connections every 5 min to prevent stale SSL
    echo=False,
    connect_args={
        "ssl": "require",
        "command_timeout": 20,          # kill queries taking >20s
        "server_settings": {
            "statement_timeout": "15000",  # postgres-side 15s limit
        },
    },
)

MLSSessionLocal = async_sessionmaker(mls_engine, expire_on_commit=False)


# ──── Application Database (Writable) ────
# Separate database for application-specific tables
# Models: User, UserActivity, ListingEmbeddings, UserPreferenceVectors, SavedSearches, TourRequests
app_engine = create_async_engine(
    settings.app_database_url,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True,
    echo=False,
)

AppSessionLocal = async_sessionmaker(app_engine, expire_on_commit=False)


# ──── Base Classes ────
class MLSBase(DeclarativeBase):
    """Base for read-only MLS models."""
    __allow_unmapped__ = True


class Base(DeclarativeBase):
    """Base for application models (writable)."""
    pass


# ──── Dependency Injection ────
async def get_mls_db() -> AsyncSession:
    """Get session for read-only MLS database."""
    async with MLSSessionLocal() as session:
        yield session


async def get_db() -> AsyncSession:
    """Get session for writable application database."""
    async with AppSessionLocal() as session:
        yield session
