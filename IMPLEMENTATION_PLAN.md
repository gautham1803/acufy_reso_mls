# Real Estate AI Platform - Implementation Plan

## Overview
Building a production-grade, AI-native real estate web application modeled on Redfin/Zillow with deep AI integration. The application connects to an existing PostgreSQL 16 MLS database on AWS Lightsail.

## Tech Stack
| Layer | Technology |
|---|---|
| **Backend** | Python 3.12 + FastAPI (async) |
| **ORM** | SQLAlchemy 2.0 + Alembic |
| **Database** | PostgreSQL 16 on Lightsail (pgvector, pg_trgm, btree_gin, postgis) |
| **AI/Agents** | LangGraph 0.2+, OpenAI text-embedding-3-small, gpt-4o |
| **Queue** | arq (Redis-backed) |
| **Frontend** | Vite + React 18 + TypeScript + Tailwind CSS + shadcn/ui |
| **Routing** | TanStack Router v1 |
| **Data Fetching** | TanStack Query v5 |
| **State** | Zustand |
| **Maps** | MapLibre GL JS + Maptiler |

## Build Phases

### Phase 1: Environment & Database Setup ✅
**Status:** Complete
- [x] Create `.env` file with placeholder values
- [x] Create `.env.example` for version control
- [x] Create `.gitignore`
- [x] Create backend/app/config.py (Pydantic Settings)
- [x] Create backend/app/database.py (SQLAlchemy async engine)
- [x] Create backend/app/main.py (FastAPI app factory)
- [x] Database credentials filled in (DB_USERNAME, DB_PASSWORD)
- [x] Run database introspection → generated `db_schema_report.md` (355KB, 60+ MLS tables)

### Phase 2: Database Models & Migrations ✅
**Status:** Complete
- [x] Created SQLAlchemy models for key MLS tables: Property, Media, Member, Office, ContactListings, ShowingRequest
- [x] Created new application models: User, UserActivity, ListingEmbeddings, UserPreferenceVectors, SavedSearches, TourRequests
- [x] Set up Alembic (init + env.py configured for async)
- [x] Created migration 001_add_application_tables.py
- [x] pgvector extension setup in migration (1536 dimensions)
- [x] Ready to run: `alembic upgrade head`

### Phase 3: Core Backend Infrastructure ✅
**Status:** Scaffolding Complete
- [x] Created APIResponse & APIMeta envelope schemas
- [x] JWT authentication middleware stub (auth.py)
- [x] Activity tracking middleware stub (activity.py)
- [ ] Implement JWT authentication logic
- [ ] Implement activity tracking logic
- [ ] Add request timing middleware
- [ ] Configure arq background task queue

### Phase 4: Listing Endpoints (`/api/v1/listings`) ⏳
**Status:** Stubs Complete, Logic TBD
- [x] GET `/` - paginated search with filters (stub)
- [x] GET `/{id}` - single listing detail (stub)
- [x] GET `/{id}/similar` - pgvector similarity (stub)
- [x] GET `/{id}/price-history` - historical data (stub)
- [x] GET `/map` - lightweight map data (stub)
- [x] GET `/featured` - recommended listings (stub)
- [ ] Implement all query logic
- [ ] Add database indexes for performance

### Phase 5: Search Endpoints (`/api/v1/search`) ⏳
**Status:** Stubs Complete
- [x] GET `/autocomplete` - pg_trgm fuzzy search (stub)
- [x] GET `/suggestions` - neighbourhood suggestions (stub)
- [x] POST `/nlp` - NLP search agent (stub)
- [x] POST `/vector` - pgvector similarity search (stub)
- [ ] Implement all query logic

### Phase 6: Embedding Pipeline ⏳
**Status:** Stubs Complete
- [x] OpenAI embedding service stub (embedding.py)
- [x] arq background task stub (tasks.py)
- [ ] Implement OpenAI API calls
- [ ] Implement batch processing with semaphore
- [ ] Generate embeddings for all listings

### Phase 7: Additional Backend Routers ✅
**Status:** Stubs Complete
- [x] `/api/v1/ai-chat` - streaming SSE responses (stub)
- [x] `/api/v1/recommendations` - personalized feed (stub)
- [x] `/api/v1/agents` - agent directory (stub)
- [x] `/api/v1/users` - authentication & profiles (stub)
- [x] `/api/v1/tours` - tour scheduling (stub)
- [x] `/api/v1/valuation` - AVM pricing (stub)
- [ ] Implement all endpoint logic

### Phase 8: LangGraph Agents ⏳
**Status:** Stubs Complete
- [x] Search Agent stub (search_agent.py)
- [x] Recommendation Agent stub (reco_agent.py)
- [ ] Implement agent graphs

### Phase 9: Frontend Scaffolding ✅
**Status:** Scaffolding Complete
- [x] Vite + React 18 + TypeScript setup (package.json, vite.config.ts)
- [x] TanStack Router configuration template
- [x] Zustand store templates
- [x] TanStack Query setup
- [x] Tailwind CSS configured
- [x] API client structure planned
- [ ] Create actual route pages

### Phase 10: Core Frontend Components
- [ ] Navbar with mega-menu (Buy, Rent, Sell, Mortgage, Agents, AI Search)
- [ ] ListingCard component with image hover behavior
- [ ] MapView component with clustering & pins
- [ ] FilterPanel component
- [ ] ImageGallery component
- [ ] SearchBar component

### Phase 11: Buy/Rent Pages
- [ ] Grid view with infinite scroll
- [ ] Map view with live pins
- [ ] Split view (list + map sync)
- [ ] Filter state in URL query params
- [ ] Listing count, sort dropdown, view toggle

### Phase 12: Listing Detail Page
- [ ] Photo gallery with thumbnails
- [ ] AI summary (auto-generated)
- [ ] Price history chart
- [ ] AVM estimate section
- [ ] Neighbourhood pulse (schools, walkability, transit)
- [ ] Similar listings carousel
- [ ] Agent card (sticky sidebar)
- [ ] Tour scheduling modal
- [ ] AI chat panel

### Phase 13: Homepage
- [ ] Hero search bar (Buy/Rent/Sell tabs)
- [ ] Featured listings grid
- [ ] Market stats bar (median price, days on market, inventory)
- [ ] Neighbourhood exploration cards
- [ ] AI Search teaser banner

### Phase 14: Sell Page
- [ ] Address input for AVM custom valuation
- [ ] Selling process timeline
- [ ] Agent finder section

### Phase 15: Mortgage Page
- [ ] Payment calculator
- [ ] Affordability calculator
- [ ] Rent vs. Buy comparison
- [ ] Refinance calculator
- [ ] All client-side math (no API calls)

### Phase 16: Agent Pages
- [ ] Agent directory (/agents) with filters
- [ ] Agent profile page (/agents/:agentId)
- [ ] Contact form
- [ ] Listings grid

### Phase 17: AI Search Page
- [ ] Chat message thread UI
- [ ] Streaming SSE response handling
- [ ] Listing carousel inline in chat
- [ ] Session persistence (Zustand + localStorage)
- [ ] History fetching from API

### Phase 18: Testing & Polish
- [ ] Backend: pytest + pytest-asyncio for all routers
- [ ] Frontend: vitest + React Testing Library
- [ ] Integration tests (API → Frontend)
- [ ] Performance optimization (indexes, query optimization)
- [ ] Accessibility audit
- [ ] Mobile responsiveness verification

## Key Files Structure
```
realestate-ai/
├── backend/
│   ├── app/
│   │   ├── main.py ✅
│   │   ├── config.py ✅
│   │   ├── database.py ✅
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routers/
│   │   ├── agents/
│   │   ├── services/
│   │   ├── workers/
│   │   └── middleware/
│   ├── alembic/
│   ├── Dockerfile ✅
│   └── requirements.txt ✅
├── frontend/
│   ├── src/
│   ├── Dockerfile ✅
│   ├── vite.config.ts ✅
│   └── package.json ✅
├── docker-compose.yml ✅
├── .env ✅
├── .env.example ✅
├── .gitignore ✅
└── IMPLEMENTATION_PLAN.md ✅
```

## Critical Next Steps
1. ✅ **Database credentials filled and introspection complete**
2. ✅ **SQLAlchemy models created**
3. ✅ **Alembic configured with migration for new tables**
4. **NEXT:** Run Alembic migration to create application tables:
   ```bash
   cd backend
   python3 -m alembic upgrade head
   ```
5. **Implement Authentication:**
   - JWT token generation and validation
   - User registration/login endpoints
   - Protected route decorators
6. **Implement Core Listing Endpoints:**
   - Query property table with filters
   - Add database indexes for performance
   - Implement pagination
7. **Build Embedding Pipeline:**
   - OpenAI API integration
   - Background task queue (arq)
   - Batch embedding generation
8. **Frontend Development:**
   - Create route pages (homepage, search, listings, etc.)
   - Build React components
   - Integrate with API via TanStack Query

## Performance Requirements
- Listing list endpoints: p95 < 200ms
- Map endpoint: p95 < 150ms
- Single listing detail: p95 < 100ms

## Code Quality Standards
- Backend: ruff (linting/formatting) + mypy (strict type checking)
- Frontend: eslint + prettier + TypeScript strict mode
- No `any` in TypeScript
- All API responses validated with Zod schemas
- JSON logging in production
- Standard error envelope on all endpoints

## Constraints
- Never modify existing MLS table schema (only add new tables)
- PostgreSQL is on Lightsail (not in docker-compose)
- All FastAPI endpoints must be async
- No lazy loading in SQLAlchemy async context
- Filter state in URL query params (shareable searches)
- API response envelope: `{data, meta?, errors?}`
