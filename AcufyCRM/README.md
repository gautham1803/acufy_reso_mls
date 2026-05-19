# Acufy CRM

> Production-grade, cloud-agnostic, LLM-agnostic Agentic AI CRM.  
> Built with FastAPI · PostgreSQL/pgvector · LangGraph · React/Vite · Auth0 · Docker.

## Quick Start

```bash
# 1. Clone and configure
cp .env.example .env
# Edit .env with your values

# 2. Start full dev stack (Postgres, Redis, MinIO, Ollama, Langfuse, Mailpit)
docker compose up -d

# 3. Run database migrations
docker compose exec backend alembic upgrade head

# 4. Seed demo data
docker compose exec backend python seed.py

# 5. Pull default Ollama model
docker compose exec ollama ollama pull llama3.2
docker compose exec ollama ollama pull nomic-embed-text
```

Frontend dev server: http://localhost:5173  
Backend API docs:   http://localhost:8000/api/docs  
Langfuse UI:        http://localhost:3000  
Mailpit UI:         http://localhost:8025  
MinIO Console:      http://localhost:9001  

## Architecture

| Layer | Technology |
|-------|-----------|
| Backend API | Python 3.12 + FastAPI |
| Database | PostgreSQL 16 + pgvector |
| ORM | SQLAlchemy 2.0 async + Alembic |
| Queue | arq + Redis OSS |
| Agents | LangGraph 0.2+ |
| LLM Abstraction | LiteLLM (Ollama local / Groq free / OpenAI / Anthropic) |
| Observability | Langfuse self-hosted |
| Storage | MinIO (dev) / S3 (prod) |
| Email | Mailpit (dev) / Resend (prod) |
| SMS | Twilio (stub in CI) |
| Auth | Auth0 free tier |
| Frontend | Vite 5 + React 18 + TypeScript 5 + Tailwind 3 + shadcn/ui |

## Development

```bash
# Backend only
cd backend
python -m venv .venv && source .venv/bin/activate
pip install uv && uv sync
uvicorn app.main:app --reload

# Frontend only
cd frontend
npm install
npm run dev

# Run tests
cd backend && pytest
cd frontend && npm run typecheck && npm run lint
```

## Phases

- [x] Phase 0–4: Monorepo scaffold, infrastructure, backend/frontend bootstrap, CI
- [ ] Phase 5: Pilot deployment (AWS Lightsail)
- [ ] Phase 6: Full CRM feature set
- [ ] Phase 7: Kubernetes / Helm

## License

Proprietary — All rights reserved.
