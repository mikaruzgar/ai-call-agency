import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.calls import router as calls_router
from app.config import get_settings
from app.db import init_db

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
        logger.info("Starting AI Call Agency...")
        await init_db()
        logger.info("Database ready.")

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return app


app = create_app()
