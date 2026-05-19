import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.config import settings
from app.database import app_engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager: warm up both DB connection pools on startup."""
    import asyncio
    from app.database import mls_engine

    logger.info("Starting up: warming up database connection pools")

    async def warm_app_db():
        try:
            async with app_engine.begin() as conn:
                await conn.execute(text("SELECT 1"))
            logger.info("App DB connection pool warmed up")
        except Exception as e:
            logger.warning(f"App DB warm-up failed: {e}")

    async def warm_mls_db():
        try:
            async with mls_engine.begin() as conn:
                await conn.execute(text("SELECT 1"))
            logger.info("MLS DB connection pool warmed up")
        except Exception as e:
            logger.warning(f"MLS DB warm-up failed (non-fatal): {e}")

    await asyncio.gather(warm_app_db(), warm_mls_db())
    yield
    logger.info("Shutting down")


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    app = FastAPI(
        title="Real Estate AI Platform",
        version="0.1.0",
        lifespan=lifespan,
        redirect_slashes=False,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://localhost:3000"]
        if settings.environment == "development"
        else ["https://yourdomain.com"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Activity tracking middleware
    from app.middleware.activity import ActivityTrackingMiddleware
    app.add_middleware(ActivityTrackingMiddleware)

    # Health check endpoint
    @app.get("/health")
    async def health_check():
        return {"status": "ok", "environment": settings.environment}

    # Serve seller-uploaded images as static files
    from pathlib import Path as _Path
    from fastapi.staticfiles import StaticFiles as _StaticFiles
    _static_dir = _Path(__file__).resolve().parent.parent / "static"
    _static_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/static", _StaticFiles(directory=str(_static_dir)), name="static")

    # Mount routers
    from app.routers import (
        listings,
        search,
        agents,
        users,
        ai_chat,
        recommendations,
        valuation,
        tours,
        sell,
    )

    app.include_router(listings.router)
    app.include_router(search.router)
    app.include_router(agents.router)
    app.include_router(users.router)
    app.include_router(ai_chat.router)
    app.include_router(recommendations.router)
    app.include_router(valuation.router)
    app.include_router(tours.router)
    app.include_router(sell.router)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.environment == "development",
    )
