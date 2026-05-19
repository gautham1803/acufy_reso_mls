# Database Architecture

## Overview

The application uses **two separate PostgreSQL databases**:

1. **MLS Database** (Read-Only) - Real estate reference data
2. **Application Database** (Writable) - Application-specific data

This separation reflects the constraint that the MLS database is read-only, while we need a writable database for user data, activities, embeddings, and preferences.

---

## MLS Database (Read-Only)

**Connection:** `postgresql+asyncpg://vravilla:***@ldb.acufy.ai:5432/reso_mls`

**Purpose:** RESO standard real estate data from the MLS

**Tables (60+):** All read-only, managed externally
- property
- media
- member
- office
- contact_listings
- showing_request
- And 50+ more RESO standard tables

**Access Pattern:**
```python
async def list_properties(db: AsyncSession = Depends(get_mls_db)):
    # Read-only queries against MLS data
    result = await db.execute(select(Property).limit(10))
    return result.scalars().all()
```

**Models:**
- Use `MLSBase` from `app.database`
- Read-only - never insert/update/delete
- Foreign keys point within MLS schema

**Key Models:**
```python
class Property(MLSBase):       # Listings
class Media(MLSBase):          # Photos/videos
class Member(MLSBase):         # Agents
class Office(MLSBase):         # Brokerages
class ContactListings(MLSBase) # Agent-listing relationships
class ShowingRequest(MLSBase)  # Tour requests
```

---

## Application Database (Writable)

**Connection:** `postgresql+asyncpg://postgres:postgres@localhost:5432/realestate_app`

**Purpose:** Application state (users, activities, embeddings, preferences)

**Environment Setup (Development):**

```bash
# Create the database
createdb realestate_app

# Or with Docker
docker run -d \
  --name postgres \
  -e POSTGRES_DB=realestate_app \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  postgres:16

# Then run migrations
alembic upgrade head
```

**Configuration:**

In `.env`:
```env
APP_DB_HOST=localhost
APP_DB_PORT=5432
APP_DB_NAME=realestate_app
APP_DB_USERNAME=postgres
APP_DB_PASSWORD=postgres
```

**Access Pattern:**
```python
async def create_user(user_data: UserRegister, db: AsyncSession = Depends(get_db)):
    # Writable queries against app data
    user = User(**user_data.dict())
    db.add(user)
    await db.commit()
    return user
```

**Models:**
- Use `Base` from `app.database`
- Full CRUD operations
- Managed by Alembic migrations

**Key Models:**
```python
class User(Base):                        # User accounts
class UserActivity(Base):                # Event tracking
class ListingEmbeddings(Base):           # pgvector embeddings
class UserPreferenceVectors(Base):       # Aggregated preferences
class SavedSearches(Base):               # Stored searches
class TourRequests(Base):                # Tour scheduling
```

---

## Migrations

**Target:** Application database only

**Command:**
```bash
cd backend
alembic upgrade head
alembic downgrade -1
```

**Location:** `backend/alembic/versions/`

**Existing Migrations:**
- `001_add_application_tables.py` - Creates users, activities, embeddings, etc.

**Important:** Migrations NEVER touch the MLS database. The Alembic env.py uses `APP_DATABASE_URL`.

---

## Two-Database Queries

### Read from MLS + Write to App

```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_mls_db, get_db

async def save_favorite_listing(
    listing_id: int,
    user_id: int,
    mls_db: AsyncSession = Depends(get_mls_db),
    app_db: AsyncSession = Depends(get_db),
):
    # Read from MLS
    property = await mls_db.execute(
        select(Property).where(Property.id == listing_id)
    )
    listing = property.scalars().first()
    
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    # Write to app database
    favorite = UserFavorite(user_id=user_id, listing_id=listing_id)
    app_db.add(favorite)
    await app_db.commit()
    
    return {"status": "saved"}
```

### Sync User Preference Vector

```python
async def update_user_preferences(
    user_id: int,
    mls_db: AsyncSession = Depends(get_mls_db),
    app_db: AsyncSession = Depends(get_db),
):
    # Get user's activity from app DB
    activities = await app_db.execute(
        select(UserActivity).where(UserActivity.user_id == user_id)
    )
    
    # For each favorite listing, get embedding from app DB
    # Then compute preference vector
    # Store back in app DB
    
    pref_vector = UserPreferenceVectors(
        user_id=user_id,
        preference_vector=computed_vector,
    )
    app_db.add(pref_vector)
    await app_db.commit()
```

---

## Production Setup

### Option 1: Same Lightsail Instance, Different Database

```bash
# On Lightsail server, create app database
createdb realestate_app

# Update .env
APP_DB_HOST=ldb.acufy.ai
APP_DB_PORT=5432
APP_DB_NAME=realestate_app
APP_DB_USERNAME=<new_user>
APP_DB_PASSWORD=<strong_password>
```

### Option 2: Separate Cloud Instance

```bash
# Create RDS instance or managed PostgreSQL on another platform

# Update .env
APP_DB_HOST=myapp-db.xxxxx.rds.amazonaws.com
APP_DB_PORT=5432
APP_DB_NAME=realestate_app
APP_DB_USERNAME=postgres
APP_DB_PASSWORD=<strong_password>
```

### Option 3: Docker with Both Databases

```yaml
# In docker-compose.yml
services:
  postgres-mls:
    # Points to Lightsail via network (read-only proxy)
    
  postgres-app:
    image: postgres:16
    environment:
      POSTGRES_DB: realestate_app
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: secure_password
    volumes:
      - app_db_data:/var/lib/postgresql/data
```

---

## Benefits of Two-Database Approach

✅ **Data Integrity**
- MLS data is protected (read-only)
- No risk of accidental modifications
- Audit trail clear: app DB is ours, MLS data is external

✅ **Scalability**
- MLS database optimized for reads (heavy indexing)
- App database optimized for writes (logs, embeddings)
- Can scale independently

✅ **Deployment Flexibility**
- MLS access via AWS (already set up)
- App database can be anywhere
- Easy to move app DB to different region/provider

✅ **Development**
- Developers can use local PostgreSQL for app DB
- No need to connect to production MLS during development
- Faster tests with local database

---

## Environment Variables

### MLS Database (Read-Only)
```env
MLS_DB_HOST=ldb.acufy.ai
MLS_DB_PORT=5432
MLS_DB_NAME=reso_mls
MLS_DB_USERNAME=vravilla
MLS_DB_PASSWORD=<password>
MLS_DATABASE_URL=postgresql+asyncpg://...
```

### Application Database (Writable)
```env
APP_DB_HOST=localhost              # or cloud host
APP_DB_PORT=5432
APP_DB_NAME=realestate_app
APP_DB_USERNAME=postgres
APP_DB_PASSWORD=postgres
APP_DATABASE_URL=postgresql+asyncpg://...
```

---

## Dependency Injection

FastAPI routes use two dependency functions:

```python
# Read-only MLS data
async def get_mls_db() -> AsyncSession:
    async with MLSSessionLocal() as session:
        yield session

# Writable application data
async def get_db() -> AsyncSession:
    async with AppSessionLocal() as session:
        yield session
```

Use in routes:
```python
@router.get("/listings/{id}")
async def get_listing(
    id: int,
    mls_db: AsyncSession = Depends(get_mls_db),  # MLS read
):
    return await mls_db.execute(select(Property).where(...))

@router.post("/users/register")
async def register(
    user_data: UserRegister,
    db: AsyncSession = Depends(get_db),  # App write
):
    db.add(User(**user_data.dict()))
    await db.commit()
```

---

## Testing

```python
# tests/conftest.py
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

@pytest_asyncio.fixture
async def test_app_db():
    """Test database (in-memory SQLite or isolated PostgreSQL)."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with AsyncSessionLocal(engine) as session:
        yield session
    
    await engine.dispose()
```

---

## Summary

| Aspect | MLS DB | App DB |
|--------|--------|--------|
| **Host** | ldb.acufy.ai | localhost (dev) / cloud (prod) |
| **Access** | Read-only | Read/Write |
| **Data** | RESO property data | Users, activities, embeddings |
| **Tables** | 60+ (external) | 6 (managed by Alembic) |
| **Migrations** | None (external) | Via Alembic |
| **Backups** | Their responsibility | Our responsibility |
| **Scaling** | Independent | Independent |

