import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.calls import router as calls_router
from app.config import get_settings
from app.db import check_db, init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()


def create_app() -> FastAPI:
    app = FastAPI(
        title="AI Call Agency",
        version="0.1.0",
        description="Reusable AI inbound call platform for small businesses.",
        docs_url="/docs" if not settings.is_production else None,
        redoc_url=None,
        openapi_url="/openapi.json" if not settings.is_production else None,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["POST", "GET"],
        allow_headers=["*"],
    )

    app.include_router(calls_router)

    @app.on_event("startup")
    async def on_startup():
        logger.info("Starting AI Call Agency (env=%s)", settings.env)
        await init_db()
        logger.info("Database initialised.")

    # ── Health endpoints ──────────────────────────────────────────────────────

    @app.get("/health", tags=["ops"])
    async def health():
        """Basic liveness check — always returns 200 if the process is up."""
        return {"status": "ok"}

    @app.get("/live", tags=["ops"])
    async def live():
        """
        Liveness probe (Kubernetes / Railway / Render).
        Returns 200 if the process is running. No dependency checks.
        """
        return {"status": "live"}

    @app.get("/ready", tags=["ops"])
    async def ready():
        """
        Readiness probe. Returns 200 only when the DB is reachable.
        Returns 503 if the database is down — load balancers should stop
        sending traffic until this recovers.
        """
        db_ok = await check_db()
        if not db_ok:
            logger.error("Readiness check failed: DB unreachable")
            return JSONResponse(
                status_code=503,
                content={"status": "not ready", "reason": "database unreachable"},
            )
        return {"status": "ready", "db": "ok"}

    return app


app = create_app()
