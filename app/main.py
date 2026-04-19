import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.calls import router as calls_router
from app.api.chat import router as chat_router
from app.config import get_settings
from app.db import check_db, init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def _validate_settings(settings) -> None:
    """
    Fail fast on startup if critical environment variables are missing.
    Cheaper than discovering problems on the first inbound call.
    """
    errors: list[str] = []

    if not settings.anthropic_api_key:
        errors.append("ANTHROPIC_API_KEY is not set")

    if settings.is_production:
        if not settings.twilio_auth_token:
            errors.append("TWILIO_AUTH_TOKEN is required in production")
        if not settings.twilio_account_sid:
            errors.append("TWILIO_ACCOUNT_SID is required in production")
        if not settings.base_url:
            errors.append(
                "BASE_URL is required in production — Twilio callbacks will be unreachable without it. "
                "Set BASE_URL=https://your-app.railway.app"
            )
        if not settings.noor_chat_token:
            logger.warning(
                "NOOR_CHAT_TOKEN is not set — Noor chat endpoint will reject all requests"
            )

    if errors:
        for msg in errors:
            logger.critical("STARTUP VALIDATION FAILED: %s", msg)
        raise RuntimeError(
            "Missing required configuration. Fix the above errors and restart. "
            f"({'; '.join(errors)})"
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    _validate_settings(settings)
    logger.info("Starting AI Call Agency (env=%s)", settings.env)
    await init_db()
    logger.info("Database initialised.")
    yield
    logger.info("AI Call Agency shutting down.")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="AI Call Agency",
        version="0.2.0",
        description="Reusable AI inbound call platform for small businesses.",
        docs_url="/docs" if not settings.is_production else None,
        redoc_url=None,
        openapi_url="/openapi.json" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # CORS — Twilio webhooks are server-to-server (not browser CORS).
    # The chat proxy is called from React Native (also not browser CORS).
    # Wildcard is acceptable here; there are no cookie/session credentials at risk.
    # If you add a browser-facing dashboard, tighten this to specific origins.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["POST", "GET"],
        allow_headers=["*"],
    )

    app.include_router(calls_router)
    app.include_router(chat_router)

    # ── Health endpoints ──────────────────────────────────────────────────────

    @app.get("/health", tags=["ops"])
    async def health():
        """Basic liveness check — always returns 200 if the process is up."""
        return {"status": "ok"}

    @app.get("/live", tags=["ops"])
    async def live():
        """Liveness probe (Railway / Render / Kubernetes)."""
        return {"status": "live"}

    @app.get("/ready", tags=["ops"])
    async def ready():
        """
        Readiness probe. Returns 200 only when the DB is reachable.
        Load balancers stop routing traffic if this returns 503.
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
