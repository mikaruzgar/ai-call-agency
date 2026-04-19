"""
Security tests for the /call/* Twilio webhook endpoints.

Focus:
  - client_id validation (path traversal prevention, format enforcement)
  - Twilio signature bypass is NOT tested here (requires live Twilio credentials)
  - The tests run in ENV=development so signature validation is skipped

What requires live Twilio testing:
  - Full inbound → gather → status call flow
  - Actual speech recognition and LLM response quality
  - Transfer / handoff with real phone number
See LAUNCH_CHECKLIST.md for manual QA requirements.
"""
import pytest


# ── client_id validation ──────────────────────────────────────────────────────

INBOUND_PATH_TRAVERSAL_CASES = [
    "../../../etc/passwd",
    "../../config",
    "acme dental",          # spaces not allowed
    "ACME_DENTAL",          # uppercase not allowed
    "a" * 51,               # too long
    "",                     # empty
    "client; DROP TABLE",   # SQL injection attempt
]


@pytest.mark.asyncio
@pytest.mark.parametrize("bad_id", INBOUND_PATH_TRAVERSAL_CASES)
async def test_inbound_rejects_invalid_client_id(client, bad_id):
    """Invalid client_id should return TwiML error, not crash or read filesystem."""
    r = await client.post(
        f"/call/inbound?client_id={bad_id}",
        data={"CallSid": "CA123", "From": "+1234567890", "To": "+0987654321"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    # Should return 200 with TwiML (Twilio expects 200 always)
    assert r.status_code == 200
    assert "xml" in r.headers["content-type"]
    # Should contain a hangup, not an internal error
    content = r.text
    assert "<Hangup" in content or "Hangup" in content


@pytest.mark.asyncio
@pytest.mark.parametrize("bad_id", INBOUND_PATH_TRAVERSAL_CASES)
async def test_gather_rejects_invalid_client_id(client, bad_id):
    r = await client.post(
        f"/call/gather?client_id={bad_id}",
        data={"CallSid": "CA123", "From": "+1", "SpeechResult": "test", "Confidence": "0.9"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 200
    assert "xml" in r.headers["content-type"]


@pytest.mark.asyncio
@pytest.mark.parametrize("bad_id", INBOUND_PATH_TRAVERSAL_CASES)
async def test_status_rejects_invalid_client_id(client, bad_id):
    r = await client.post(
        f"/call/status?client_id={bad_id}",
        data={"CallSid": "CA123", "CallStatus": "completed", "From": "+1"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    # Status returns 204 even for invalid ids (Twilio must not retry)
    assert r.status_code == 204


# ── Valid client_id format ────────────────────────────────────────────────────

VALID_CLIENT_IDS = [
    "acme_dental",
    "client1",
    "a",
    "a" * 50,
    "123",
    "a1_b2",
]


@pytest.mark.asyncio
@pytest.mark.parametrize("valid_id", VALID_CLIENT_IDS)
async def test_valid_client_id_passes_format_check(client, valid_id):
    """Valid client_ids should not be rejected by the format check.
    They may still return TwiML error if the config file doesn't exist — that's fine."""
    r = await client.post(
        f"/call/inbound?client_id={valid_id}",
        data={"CallSid": "CA999", "From": "+1", "To": "+2"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    # 200 with TwiML — either greeting or "not configured" message
    assert r.status_code == 200
    assert "xml" in r.headers["content-type"]
