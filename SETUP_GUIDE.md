# Setup Guide - Two Database Architecture

## Important Update

The database architecture has been updated to use **two separate PostgreSQL databases**:

1. **MLS Database** (ldb.acufy.ai) - Read-only reference data
2. **Application Database** (localhost or cloud) - Writable application data

This reflects the constraint that the MLS database is read-only.

---

## Environment Variables Updated

Your `.env` file now has two database configurations:

```env
# MLS Database (Read-Only) - Already configured
MLS_DB_HOST=ldb.acufy.ai
MLS_DB_PORT=5432
MLS_DB_NAME=reso_mls
MLS_DB_USERNAME=vravilla
MLS_DB_PASSWORD=lRaVilla!26@

# Application Database (Writable) - You need to set up
APP_DB_HOST=localhost
APP_DB_PORT=5432
APP_DB_NAME=realestate_app
APP_DB_USERNAME=postgres
APP_DB_PASSWORD=postgres
```

---

## Step 1: Create Application Database

### Option A: Using PostgreSQL locally

```bash
# Install PostgreSQL 16
brew install postgresql@16

# Start PostgreSQL
brew services start postgresql@16

# Create the database
createdb realestate_app

# Verify it works
psql realestate_app -c "SELECT version();"
```

### Option B: Using Docker

```bash
# Start PostgreSQL in Docker
docker run -d \
  --name realestate-postgres \
  -e POSTGRES_DB=realestate_app \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  postgres:16

# Verify it works
psql -h localhost -U postgres -d realestate_app -c "SELECT version();"
```

### Option C: Using Docker Compose (Recommended)

Add to `docker-compose.yml`:
```yaml
services:
  postgres-app:
    image: postgres:16
    environment:
      POSTGRES_DB: realestate_app
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

Then run:
```bash
docker-compose up postgres-app
```

---

## Step 2: Update Configuration (if needed)

Edit `.env` if your PostgreSQL is on a different host or port:

```env
APP_DB_HOST=localhost        # or your-cloud-host.com
APP_DB_PORT=5432
APP_DB_NAME=realestate_app
APP_DB_USERNAME=postgres
APP_DB_PASSWORD=postgres
```

---

## Step 3: Run Migrations

Create the application tables:

```bash
cd backend
python3 -m pip install -r requirements.txt
python3 -m alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.migration] Running upgrade  -> 001, add application tables
```

**Tables created:**
- `users` - User accounts
- `user_activity` - Event tracking
- `listing_embeddings` - pgvector embeddings
- `user_preference_vectors` - Preference vectors
- `saved_searches` - Saved searches
- `tour_requests` - Tour requests

---

## Step 4: Verify Setup

```bash
# Check MLS database connection
psql -h ldb.acufy.ai -U vravilla -d reso_mls -c "SELECT COUNT(*) FROM property;"
# Output: Should show number of properties

# Check app database
psql -h localhost -U postgres -d realestate_app -c "SELECT * FROM information_schema.tables WHERE table_schema = 'public';"
# Output: Should list all 6 new tables
```

---

## Step 5: Start the Application

```bash
# Backend
cd backend
uvicorn app.main:app --reload

# Frontend (in another terminal)
cd frontend
npm run dev

# Worker (in another terminal, if using arq)
cd backend
python -m arq app.workers.tasks.WorkerSettings
```

---

## Key Changes Made

### 1. Config File (`backend/app/config.py`)
Now has two database configurations:
- `mls_database_url` - Read-only MLS database
- `app_database_url` - Writable application database

### 2. Database File (`backend/app/database.py`)
Now has:
- `mls_engine` + `MLSSessionLocal` - For MLS queries
- `app_engine` + `AppSessionLocal` - For app queries
- `MLSBase` and `Base` - Separate base classes
- `get_mls_db()` - Dependency for MLS queries
- `get_db()` - Dependency for app queries

### 3. Models
- MLS models (Property, Media, Member, etc.) use `MLSBase`
- App models (User, UserActivity, etc.) use `Base`

### 4. Migrations
- Alembic now targets `app_database_url` only
- Never touches the MLS database

### 5. API Routes
Routes can now depend on both databases:

```python
@router.get("/listings/{id}")
async def get_listing(
    id: int,
    mls_db: AsyncSession = Depends(get_mls_db),
):
    property = await mls_db.execute(
        select(Property).where(Property.id == id)
    )
    return property.scalars().first()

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

---

## Troubleshooting

### "Connection refused" on localhost:5432
PostgreSQL is not running. Start it:
```bash
brew services start postgresql@16
# or
docker-compose up postgres-app
```

### "FATAL: database 'realestate_app' does not exist"
Create it:
```bash
createdb realestate_app
```

### "Alembic table not found"
Run migrations:
```bash
alembic upgrade head
```

### "Permission denied" on ldb.acufy.ai
MLS credentials in `.env` are incorrect. Check DB_USERNAME and DB_PASSWORD.

---

## Production Deployment

For production, update `.env`:

```env
# App database on cloud (AWS RDS, DigitalOcean, etc.)
APP_DB_HOST=myapp-db.xxxxx.rds.amazonaws.com
APP_DB_PORT=5432
APP_DB_NAME=realestate_app
APP_DB_USERNAME=postgres
APP_DB_PASSWORD=<strong_password>
```

See `DATABASE_ARCHITECTURE.md` for more options.

---

## Files Modified

- ✅ `.env` - Two database URLs
- ✅ `.env.example` - Two database configuration templates
- ✅ `backend/app/config.py` - Two database settings
- ✅ `backend/app/database.py` - Two engines and session makers
- ✅ `backend/alembic/env.py` - Targets app database only
- ✅ `backend/app/models/property.py` - Uses `MLSBase`
- ✅ `backend/app/models/media.py` - Uses `MLSBase`
- ✅ `backend/app/models/member.py` - Uses `MLSBase`
- ✅ `backend/app/models/office.py` - Uses `MLSBase`
- ✅ `backend/app/models/contact_listings.py` - Uses `MLSBase`
- ✅ `backend/app/models/showing_request.py` - Uses `MLSBase`
- ✅ New: `DATABASE_ARCHITECTURE.md` - Complete explanation

---

## Next Steps

1. ✅ Create application database (PostgreSQL)
2. ✅ Run `alembic upgrade head`
3. ✅ Implement authentication endpoints
4. ✅ Build listing query logic
5. ✅ Create embedding pipeline

See `IMPLEMENTATION_PLAN.md` for the full roadmap.
