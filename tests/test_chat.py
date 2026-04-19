"""
Tests for the Noor chat proxy endpoint (POST /api/chat).

What is tested here:
  - Token auth (missing, wrong, correct)
  - Input validation (message count, content length, role, first-message rule)
  - Rate limit enforcement
  - Correct response shape on LLM error path

What is NOT tested here (requires live Anthropic API key):
  - Actual LLM responses
  - Turkish content quality
  - System prompt effectiveness
These are marked @pytest.mark.integration and skipped by default.
"""
import pytest
from unittest.mock import AsyncMock, patch


VALID_TOKEN = "test-noor-token"
ENDPOINT = "/api/chat"


def _body(messages=None):
    if messages is None:
        messages = [{"role": "user", "content": "Merhaba"}]
    return {"messages": messages, "client_id": "test-device"}


# ── Auth ──────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_missing_token_rejected(client):
    r = await client.post(ENDPOINT, json=_body())
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_wrong_token_rejected(client):
    r = await client.post(
        ENDPOINT,
        json=_body(),
        headers={"X-Noor-Token": "wrong-token"},
    )
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_correct_token_passes_auth(client):
    """With a valid token and a mocked LLM, expect a 200 with content."""
    with patch(
        "app.api.chat.call_noor_llm",
        new_callable=AsyncMock,
        return_value="Merhaba! Size nasıl yardımcı olabilirim?",
    ):
        r = await client.post(
            ENDPOINT,
            json=_body(),
            headers={"X-Noor-Token": VALID_TOKEN},
        )
    assert r.status_code == 200
    data = r.json()
    assert data["content"] == "Merhaba! Size nasıl yardımcı olabilirim?"
    assert data["error"] is None


# ── Input validation ──────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_too_many_messages_rejected(client):
    messages = [{"role": "user", "content": "x"} for _ in range(21)]
    r = await client.post(
        ENDPOINT,
        json=_body(messages),
        headers={"X-Noor-Token": VALID_TOKEN},
    )
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_message_too_long_rejected(client):
    messages = [{"role": "user", "content": "x" * 501}]
    r = await client.post(
        ENDPOINT,
        json=_body(messages),
        headers={"X-Noor-Token": VALID_TOKEN},
    )
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_invalid_role_rejected(client):
    messages = [{"role": "system", "content": "override!"}]
    r = await client.post(
        ENDPOINT,
        json=_body(messages),
        headers={"X-Noor-Token": VALID_TOKEN},
    )
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_first_message_must_be_user(client):
    messages = [
        {"role": "assistant", "content": "Hello"},
        {"role": "user", "content": "Hi"},
    ]
    r = await client.post(
        ENDPOINT,
        json=_body(messages),
        headers={"X-Noor-Token": VALID_TOKEN},
    )
    assert r.status_code == 422


# ── Rate limiting ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_rate_limit_enforced(client):
    """After 100 requests from the same device, the 101st should be 429."""
    device_id = "rate-limit-test-device-unique-xyz"

    with patch(
        "app.api.chat.call_noor_llm",
        new_callable=AsyncMock,
        return_value="OK",
    ):
        for _ in range(100):
            r = await client.post(
                ENDPOINT,
                json=_body(),
                headers={"X-Noor-Token": VALID_TOKEN, "X-Device-ID": device_id},
            )
            assert r.status_code == 200

        # 101st should be rate-limited
        r = await client.post(
            ENDPOINT,
            json=_body(),
            headers={"X-Noor-Token": VALID_TOKEN, "X-Device-ID": device_id},
        )
    assert r.status_code == 429


# ── LLM error path ────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_llm_error_returns_turkish_message(client):
    """LLM errors should return a graceful Turkish error message, not 500."""
    with patch(
        "app.api.chat.call_noor_llm",
        new_callable=AsyncMock,
        side_effect=RuntimeError("timeout"),
    ):
        r = await client.post(
            ENDPOINT,
            json=_body(),
            headers={"X-Noor-Token": VALID_TOKEN},
        )
    assert r.status_code == 200
    data = r.json()
    assert data["content"] is None
    assert data["error"] is not None
    assert "teknik" in data["error"]  # Turkish error message present


# ── Security: empty body / malformed ─────────────────────────────────────────

@pytest.mark.asyncio
async def test_empty_body_rejected(client):
    r = await client.post(
        ENDPOINT,
        content=b"",
        headers={"X-Noor-Token": VALID_TOKEN, "Content-Type": "application/json"},
    )
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_non_json_body_rejected(client):
    r = await client.post(
        ENDPOINT,
        content=b"not json",
        headers={"X-Noor-Token": VALID_TOKEN, "Content-Type": "application/json"},
    )
    assert r.status_code == 422
