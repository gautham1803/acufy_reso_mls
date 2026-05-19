# Architecture Change: Two-Database Approach

## Problem

The MLS database (`reso_mls` on ldb.acufy.ai) is **read-only**. We cannot:
- Create new tables
- Insert, update, or delete data
- Run Alembic migrations

However, we need to store:
- User accounts and authentication
- User activity tracking
- Listing embeddings (pgvector)
- User preference vectors
- Saved searches
- Tour requests

## Solution

**Use two separate databases:**

```
┌─────────────────────────┐         ┌──────────────────────────┐
│  MLS Database           │         │ Application Database     │
│  (ldb.acufy.ai:5432)    │         │ (localhost:5432)         │
│                         │         │                          │
│  • property      (RO)   │         │ • users          (RW)    │
│  • media         (RO)   │         │ • user_activity  (RW)    │
│  • member        (RO)   │         │ • listing_embeds (RW)    │
│  • office        (RO)   │         │ • pref_vectors   (RW)    │
│  • contact_list. (RO)   │         │ • saved_searches (RW)    │
│  • showing_req.  (RO)   │         │ • tour_requests  (RW)    │
│  • ... 55+ more  (RO)   │         │                          │
│                         │         │                          │
│  PostgreSQL 16          │         │ PostgreSQL 16            │
│  External (AWS)         │         │ Local or Cloud           │
└─────────────────────────┘         └──────────────────────────┘
        Read-Only                           Read-Write
        No Migrations                     Alembic Managed
```

---

## Changes Made

### 1. Configuration (`app/config.py`)

**Before:**
```python
class Settings(BaseSettings):
    db_host: str
    database_url: str
```

**After:**
```python
class Settings(BaseSettings):
    # MLS Database (Read-Only)
    mls_db_host: str
    mls_database_url: str
    
    # Application Database (Writable)
    app_db_host: str
    app_database_url: str
```

### 2. Environment Variables

**Before:**
```env
DB_HOST=ldb.acufy.ai
DB_USERNAME=vravilla
DATABASE_URL=postgresql+asyncpg://...
```

**After:**
```env
# MLS Database
MLS_DB_HOST=ldb.acufy.ai
MLS_DB_USERNAME=vravilla
MLS_DATABASE_URL=postgresql+asyncpg://...

# Application Database
APP_DB_HOST=localhost
APP_DB_USERNAME=postgres
APP_DATABASE_URL=postgresql+asyncpg://...
```

### 3. Database Layer (`app/database.py`)

**Before:**
```python
engine = create_async_engine(settings.database_url)
AsyncSessionLocal = async_sessionmaker(engine)
class Base(DeclarativeBase): pass
async def get_db() -> AsyncSession: yield session
```

**After:**
```python
# MLS (Read-Only)
mls_engine = create_async_engine(settings.mls_database_url)
MLSSessionLocal = async_sessionmaker(mls_engine)
class MLSBase(DeclarativeBase): pass
async def get_mls_db() -> AsyncSession: yield session

# Application (Writable)
app_engine = create_async_engine(settings.app_database_url)
AppSessionLocal = async_sessionmaker(app_engine)
class Base(DeclarativeBase): pass
async def get_db() -> AsyncSession: yield session
```

### 4. Models

**Before:**
```python
class Property(Base):      # MLS data
    __tablename__ = "property"

class User(Base):          # App data
    __tablename__ = "users"
```

**After:**
```python
# MLS Models (Read-Only)
class Property(MLSBase):   # Points to MLS database
    __tablename__ = "property"

class Media(MLSBase):
    __tablename__ = "media"

# App Models (Writable)
class User(Base):          # Points to app database
    __tablename__ = "users"

class UserActivity(Base):
    __tablename__ = "user_activity"
```

### 5. Alembic Configuration (`alembic/env.py`)

**Before:**
```python
target_metadata = Base.metadata
url = settings.database_url
```

**After:**
```python
# Only app database metadata
target_metadata = Base.metadata
url = settings.app_database_url
# NOTE: Never targets MLS database
```

### 6. API Routes

**Before:**
```python
@router.get("/listings")
async def list_listings(db: AsyncSession = Depends(get_db)):
    # Mixed MLS + app queries
    pass
```

**After:**
```python
@router.get("/listings")
async def list_listings(
    mls_db: AsyncSession = Depends(get_mls_db),  # Read MLS
    db: AsyncSession = Depends(get_db),           # Use app DB
):
    # Read from MLS
    listings = await mls_db.execute(select(Property))
    
    # Write to app (activities, preferences, etc.)
    activity = UserActivity(...)
    db.add(activity)
    await db.commit()
```

---

## Benefits

✅ **Data Integrity**
- MLS data protected from accidental modification
- Clear separation of concerns

✅ **Flexibility**
- App database can be anywhere (local, cloud, different provider)
- Can scale independently

✅ **Development**
- Local PostgreSQL for fast iteration
- No need to connect to production during testing

✅ **Compliance**
- Respects MLS read-only constraint
- Audit trail: who created what data

✅ **Operations**
- MLS backup/maintenance is external concern
- App database is our responsibility only

---

## Migration Path

### Current State
- ✅ Two database configs in place
- ✅ MLS models use `MLSBase`
- ✅ App models use `Base`
- ✅ Alembic targets app database

### Next Steps
1. Create application database:
   ```bash
   createdb realestate_app
   ```

2. Run migrations:
   ```bash
   alembic upgrade head
   ```

3. Verify both databases:
   ```bash
   # MLS (read-only)
   psql -h ldb.acufy.ai -U vravilla -d reso_mls -c "SELECT COUNT(*) FROM property;"
   
   # App (writable)
   psql -h localhost -U postgres -d realestate_app -c "SELECT table_name FROM information_schema.tables WHERE table_schema='public';"
   ```

---

## Files Changed

| File | Change |
|------|--------|
| `.env` | Two database URLs |
| `.env.example` | Two database templates |
| `app/config.py` | Two database configs |
| `app/database.py` | Two engines + sessions |
| `alembic/env.py` | Targets app DB only |
| `models/property.py` | Uses `MLSBase` |
| `models/media.py` | Uses `MLSBase` |
| `models/member.py` | Uses `MLSBase` |
| `models/office.py` | Uses `MLSBase` |
| `models/contact_listings.py` | Uses `MLSBase` |
| `models/showing_request.py` | Uses `MLSBase` |

## New Documentation

| File | Purpose |
|------|---------|
| `DATABASE_ARCHITECTURE.md` | Complete architecture explanation |
| `SETUP_GUIDE.md` | Step-by-step setup instructions |
| `ARCHITECTURE_CHANGE.md` | This file - change summary |

---

## Code Examples

### Reading from MLS
```python
from app.database import get_mls_db
from app.models import Property

@router.get("/listings")
async def list_listings(mls_db: AsyncSession = Depends(get_mls_db)):
    result = await mls_db.execute(select(Property).limit(10))
    return result.scalars().all()
```

### Writing to App Database
```python
from app.database import get_db
from app.models import User, UserActivity

@router.post("/users/register")
async def register(
    user_data: UserRegister,
    db: AsyncSession = Depends(get_db),
):
    user = User(**user_data.dict())
    db.add(user)
    await db.commit()
    return user
```

### Reading + Writing
```python
@router.post("/favorites/{listing_id}")
async def add_favorite(
    listing_id: int,
    user_id: int,
    mls_db: AsyncSession = Depends(get_mls_db),
    db: AsyncSession = Depends(get_db),
):
    # Verify listing exists in MLS
    listing = await mls_db.execute(
        select(Property).where(Property.id == listing_id)
    )
    if not listing.scalars().first():
        raise HTTPException(status_code=404)
    
    # Record activity in app DB
    activity = UserActivity(
        user_id=user_id,
        listing_id=listing_id,
        event_type="favourite_add",
    )
    db.add(activity)
    await db.commit()
    
    return {"status": "saved"}
```

---

## Deployment Considerations

### Development
```env
MLS_DATABASE_URL=postgresql+asyncpg://vravilla:***@ldb.acufy.ai:5432/reso_mls
APP_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/realestate_app
```

### Production
```env
MLS_DATABASE_URL=postgresql+asyncpg://vravilla:***@ldb.acufy.ai:5432/reso_mls
APP_DATABASE_URL=postgresql+asyncpg://postgres:***@myapp-db.rds.amazonaws.com:5432/realestate_app
```

Key: MLS connection never changes, app database moves to production host.

---

## Testing

```python
@pytest.fixture
async def test_app_db():
    """Isolated app database for testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with AsyncSession(engine) as session:
        yield session

@pytest.fixture
async def test_mls_db():
    """Mock MLS database (read-only data).
    
    In tests, either:
    1. Use real MLS database (slow)
    2. Use mock/fixture data
    3. Use test snapshot of MLS schema
    """
    # Option: Use real MLS for integration tests
    async with MLSSessionLocal() as session:
        yield session
```

---

## Summary

The architecture change ensures we respect the MLS database's read-only nature while maintaining full control over our application data. This is a **standard pattern** in real estate tech where MLS data is reference information and application data (users, preferences, embeddings) is maintained separately.

**Status:** ✅ Architecture implemented and documented
**Next:** Create application database and run migrations
