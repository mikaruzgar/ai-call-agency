"""
Shared fixtures for the AI Call Agency test suite.

Test strategy:
  - Unit tests run against the FastAPI app with a real in-memory SQLite DB.
  - Twilio signature validation is bypassed (ENV=development).
  - LLM calls are NOT mocked here; integration tests that need real LLM responses
    are marked @pytest.mark.integration and skipped by default.
  - Twilio webhooks cannot be fully tested without a live phone number and are
    documented as manual QA requirements in LAUNCH_CHECKLIST.md.
"""
import os

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

# Use an in-memory SQLite DB for tests — never touches the dev database.
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("ANTHROPIC_API_KEY", "test-key-not-used-in-unit-tests")
os.environ.setdefault("ENV", "development")
os.environ.setdefault("NOOR_CHAT_TOKEN", "test-noor-token")

# Import after setting env vars so Settings picks them up before lru_cache fires.
from app.main import app  # noqa: E402


@pytest_asyncio.fixture
async def client():
    """Async HTTP client wired to the FastAPI app."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
