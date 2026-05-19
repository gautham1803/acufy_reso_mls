# Real Estate AI Platform

An AI-native real estate web application modeled on Redfin/Zillow with deep AI integration throughout. The platform connects to an existing PostgreSQL 16 MLS database on AWS Lightsail.

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.12 + FastAPI (async) |
| **Database** | PostgreSQL 16 (pgvector, pg_trgm, postgis) |
| **ORM** | SQLAlchemy 2.0 + Alembic |
| **AI/Agents** | LangGraph 0.2+, OpenAI (embeddings + gpt-4o) |
| **Queue** | arq (Redis-backed) |
| **Frontend** | Vite + React 18 + TypeScript + Tailwind CSS |
| **Routing** | TanStack Router v1 |
| **Data Fetching** | TanStack Query v5 |
| **State Management** | Zustand |
| **Maps** | MapLibre GL JS + Maptiler |

## Project Structure

```
realestate-ai/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── config.py            # Pydantic Settings
│   │   ├── database.py          # SQLAlchemy async
│   │   ├── models/              # ORM models
│   │   ├── schemas/             # Pydantic request/response
│   │   ├── routers/             # API endpoints
│   │   ├── services/            # Business logic
│   │   ├── agents/              # LangGraph agents
│   │   ├── workers/             # Background tasks
│   │   └── middleware/          # Auth, activity tracking
│   ├── alembic/                 # Database migrations
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── routes/              # TanStack Router pages
│   │   ├── components/          # React components
│   │   ├── store/               # Zustand stores
│   │   ├── hooks/               # Custom hooks
│   │   ├── lib/                 # Utilities
│   │   └── types/               # TypeScript types
│   ├── package.json
│   ├── vite.config.ts
│   └── Dockerfile
├── docker-compose.yml
├── .env                         # Local config (do not commit)
├── .env.example                 # Template (commit this)
├── .gitignore
├── db_schema_report.md          # Database introspection output
└── IMPLEMENTATION_PLAN.md       # Detailed build plan
```

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL 16 (on Lightsail - external)
- Redis (local or external)

### Environment Setup

1. **Configure `.env`** with database credentials:

```bash
cp .env.example .env
# Edit .env with your actual credentials:
# DB_USERNAME=<your_username>
# DB_PASSWORD=<your_password>
# JWT_SECRET=<generate_random_string>
# OPENAI_API_KEY=<your_openai_key>
# MAPTILER_API_KEY=<your_maptiler_key>
```

2. **Backend setup**:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Frontend setup**:

```bash
cd frontend
npm install
```

### Databases

The application uses **two separate PostgreSQL databases**:

### 1. MLS Database (Read-Only)
**Host:** `ldb.acufy.ai:5432` (AWS Lightsail)  
**Database:** `reso_mls`  
**Tables:** 60+ RESO standard tables (property, media, member, office, etc.)  
**Access:** Read-only queries only  
**Schema:** Introspected in `db_schema_report.md`

### 2. Application Database (Writable)
**Host:** `localhost:5432` (development) or cloud host (production)  
**Database:** `realestate_app`  
**Tables:** Users, activities, embeddings, preferences  
**Access:** Full CRUD via Alembic migrations

**Local setup (development):**

```bash
# Create PostgreSQL database
createdb realestate_app

# Run migrations to create tables
cd backend
alembic upgrade head
```

**Or with Docker:**
```bash
docker run -d \
  --name postgres \
  -e POSTGRES_DB=realestate_app \
  -p 5432:5432 \
  postgres:16
```

See `DATABASE_ARCHITECTURE.md` for complete setup instructions.

### Running Locally

**With Docker Compose**:

```bash
docker-compose up
```

Access:
- Backend: http://localhost:8000
- Frontend: http://localhost:5173
- Health check: http://localhost:8000/health

**Without Docker**:

Terminal 1 - Backend:
```bash
cd backend
uvicorn app.main:app --reload
```

Terminal 2 - Frontend:
```bash
cd frontend
npm run dev
```

Terminal 3 - Redis (if running locally):
```bash
redis-server
```

Terminal 4 - Background worker:
```bash
cd backend
python -m arq app.workers.tasks.WorkerSettings
```

## API Documentation

Once running, visit `http://localhost:8000/docs` for interactive Swagger documentation.

### Key Endpoints

**Listings**:
- `GET /api/v1/listings` - Search listings with filters
- `GET /api/v1/listings/{id}` - Listing detail
- `GET /api/v1/listings/{id}/similar` - Similar listings (pgvector)
- `GET /api/v1/listings/map` - Map data (lightweight)
- `GET /api/v1/listings/featured` - Featured listings

**Search**:
- `POST /api/v1/search/nlp` - NLP search agent
- `GET /api/v1/search/autocomplete` - Address autocomplete
- `GET /api/v1/search/suggestions` - Neighbourhood suggestions

**Users**:
- `POST /api/v1/users/register` - Create account
- `POST /api/v1/users/login` - JWT authentication
- `GET /api/v1/users/me` - Profile
- `GET /api/v1/users/me/favourites` - Saved listings

**AI Chat**:
- `POST /api/v1/ai-chat/message` - Send message (SSE streaming)
- `GET /api/v1/ai-chat/history/{session_id}` - Chat history

**Agents**:
- `GET /api/v1/agents` - Agent directory
- `GET /api/v1/agents/{id}` - Agent profile

**More**: See `IMPLEMENTATION_PLAN.md` for complete API specification.

## Database Models

**Existing MLS tables** (reflected):
- `property` - Listings
- `media` - Photos/videos
- `member` - Agents
- `office` - Brokerages
- `contact_listings` - Agent-listing relationships
- `showing_request` - Tour requests
- And 50+ more RESO standard tables

**New application tables**:
- `users` - User accounts
- `user_activity` - Event tracking (views, clicks, searches)
- `listing_embeddings` - pgvector (1536 dimensions)
- `user_preference_vectors` - Per-user aggregated vector
- `saved_searches` - Stored search queries
- `tour_requests` - Tour scheduling

## Architecture

### Backend

**FastAPI** async architecture with:
- **SQLAlchemy 2.0** ORM (async throughout)
- **Alembic** for migrations (additive only - never modify MLS schema)
- **Pydantic V2** for validation
- **LangGraph** for AI agents
- **arq** for background jobs (Redis)

### Frontend

**Vite + React 18** with:
- **TanStack Router** for file-based routing
- **TanStack Query** for server state
- **Zustand** for client state
- **Tailwind CSS** for styling
- **MapLibre GL JS** for maps
- **TypeScript** strict mode

## Key Features

### Phase 1: Core (In Progress)
- [x] Database introspection
- [x] SQLAlchemy models
- [x] Alembic migrations
- [x] FastAPI app scaffolding
- [x] Router structure
- [ ] Authentication middleware
- [ ] Activity tracking

### Phase 2: Listings & Search
- [ ] Listing endpoints with filters
- [ ] pgvector similarity search
- [ ] NLP search agent (LangGraph)
- [ ] Autocomplete with pg_trgm
- [ ] Embedding pipeline

### Phase 3: Frontend Pages
- [ ] Homepage
- [ ] Buy/Rent search results (grid/map/split)
- [ ] Listing detail page
- [ ] AI chat interface
- [ ] Agent directory & profiles
- [ ] Mortgage calculators

### Phase 4: AI & Recommendations
- [ ] Search agent (parse intent → search → rank)
- [ ] Recommendation agent (preference vectors)
- [ ] AVM valuation model
- [ ] Neighbourhood enrichment

### Phase 5: Polish & Deployment
- [ ] End-to-end testing
- [ ] Performance optimization
- [ ] Mobile responsiveness
- [ ] Accessibility audit

## Performance Targets

- Listing list endpoints: p95 < 200ms
- Map endpoint: p95 < 150ms
- Listing detail: p95 < 100ms

## Code Quality

- Backend: `ruff` + `mypy` (strict)
- Frontend: `eslint` + `prettier` + `TypeScript`
- Type safety: No `any` in TypeScript
- Error handling: Standard envelope on all endpoints

## Environment Variables

Required:
- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USERNAME`, `DB_PASSWORD`
- `JWT_SECRET`, `OPENAI_API_KEY`, `MAPTILER_API_KEY`

Optional:
- `REDIS_URL` (default: redis://localhost:6379)
- `ENVIRONMENT` (default: development)

See `.env.example` for full list.

## Contributing

All work follows the `IMPLEMENTATION_PLAN.md` build order. Each phase should be completed and tested before proceeding to the next.

## License

Proprietary - see LICENSE file.

## Support

For issues or questions, see `IMPLEMENTATION_PLAN.md` for detailed specification and build instructions.
