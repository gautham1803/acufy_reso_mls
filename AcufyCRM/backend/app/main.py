"""Acufy CRM — FastAPI application factory."""
from __future__ import annotations

import contextlib
from collections.abc import AsyncIterator
from typing import Any

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.db import engine
from app.core.logging import configure_logging
from app.routers.admin import router as admin_router
from app.routers.accounts import router as accounts_router
from app.routers.contacts import router as contacts_router
from app.routers.leads import router as leads_router
from app.routers.products import router as products_router
from app.routers.deals import router as deals_router
from app.routers.activities import router as activities_router
from app.routers.tasks import router as tasks_router
from app.routers.documents import router as documents_router
from app.routers.calendar import router as calendar_router
from app.routers.consent import router as consent_router, webhook_router
from app.routers.imports import router as imports_router
from app.routers.notifications import router as notifications_router
from app.routers.ws import router as ws_router
from app.routers.ai import router as ai_router
from app.routers.auth import router as auth_router
from app.routers.properties import router as properties_router

logger: structlog.BoundLogger = structlog.get_logger(__name__)


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Startup / shutdown lifecycle manager."""
    configure_logging()
    logger.info(
        "acufy_crm.startup",
        env=settings.app_env,
        debug=settings.app_debug,
        version=app.version,
    )
    # Initialize Redis pool
    from app.core.redis import get_redis_pool
    await get_redis_pool()

    # Initialize persistent Postgres checkpointer for LangGraph HITL state
    from app.ai.graph import init_pg_checkpointer, close_pg_checkpointer
    try:
        await init_pg_checkpointer(str(settings.database_url))
        logger.info("pg_checkpointer.ready")
    except Exception as exc:
        logger.warning("pg_checkpointer.init_failed", error=str(exc))

    yield

    # Cleanup
    await close_pg_checkpointer()
    from app.core.redis import close_redis_pool
    await close_redis_pool()
    await engine.dispose()
    logger.info("acufy_crm.shutdown")


def create_app() -> FastAPI:
    """Application factory — returns configured FastAPI instance."""
    app = FastAPI(
        title="Acufy CRM API",
        version="0.1.0",
        description="Production-grade Agentic AI CRM",
        docs_url="/api/docs" if settings.app_debug else None,
        redoc_url="/api/redoc" if settings.app_debug else None,
        openapi_url="/api/openapi.json" if settings.app_debug else None,
        lifespan=lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Health endpoint ────────────────────────────────────────────────────────
    @app.get("/health", tags=["ops"], include_in_schema=False)
    async def health_check() -> dict[str, Any]:
        return {"status": "ok", "version": app.version, "env": settings.app_env}

    # ── API routers ────────────────────────────────────────────────────────────
    v1 = "/api/v1"
    app.include_router(admin_router, prefix=f"{v1}/admin")
    app.include_router(accounts_router, prefix=v1)
    app.include_router(contacts_router, prefix=v1)
    app.include_router(leads_router, prefix=v1)
    app.include_router(products_router, prefix=v1)
    app.include_router(deals_router, prefix=v1)
    app.include_router(activities_router, prefix=v1)
    app.include_router(tasks_router, prefix=v1)
    app.include_router(documents_router, prefix=v1)
    app.include_router(calendar_router, prefix=v1)
    app.include_router(consent_router, prefix=v1)
    app.include_router(webhook_router, prefix=v1)
    app.include_router(imports_router, prefix=v1)
    app.include_router(notifications_router, prefix=v1)
    from app.routers.approvals import router as approvals_router
    app.include_router(approvals_router, prefix=v1)
    app.include_router(auth_router, prefix=f"{v1}/auth")
    # (Dev-only quick-login removed) Do not include dev-auth router.
    
    # AI Swarm endpoints
    app.include_router(ai_router, prefix=v1)

    # MLS property sync
    app.include_router(properties_router, prefix=v1)

    # WebSocket (no prefix — path is /ws)
    app.include_router(ws_router)

    return app


app = create_app()
