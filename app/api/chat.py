"""
Noor app chat proxy endpoint.

POST /api/chat
  Headers:
    X-Noor-Token   — shared build-time secret (obfuscation layer, not real auth)
    X-Device-ID    — client UUID for per-device rate limiting
  Body: NoorChatRequest
  Response: NoorChatResponse

Security posture (documented honestly):
  - X-Noor-Token is embedded in the mobile app bundle and is therefore not a
    secret. It functions as an API-key-shaped deterrent against casual abuse.
    A determined attacker can extract it from the APK/IPA.
  - Real abuse protection is the server-side rate limit (100 req/device/day).
  - The Anthropic API key never leaves this server.
  - hmac.compare_digest is used to avoid timing side-channel on the token check.
"""
import hmac
import logging

from fastapi import APIRouter, Header, HTTPException, Request

from app.config import get_settings
from app.schemas import NoorChatRequest, NoorChatResponse
from app.services.noor_chat import call_noor_llm, check_rate_limit

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["noor"])

# Hard limits on incoming payload — defence against oversized requests
_MAX_MESSAGES = 20       # max conversation turns sent per request
_MAX_MSG_CHARS = 500     # max characters per individual message
_VALID_ROLES = {"user", "assistant"}


@router.post("/chat", response_model=NoorChatResponse)
async def noor_chat(
    body: NoorChatRequest,
    request: Request,
    x_noor_token: str = Header(default=""),
    x_device_id: str = Header(default=""),
) -> NoorChatResponse:
    settings = get_settings()

    # ── Token validation (timing-safe) ────────────────────────────────────────
    expected = settings.noor_chat_token
    if not expected:
        # Token not configured → reject all requests (safe default)
        logger.warning(
            "noor/chat: NOOR_CHAT_TOKEN not set — rejecting request from %s",
            request.client.host if request.client else "unknown",
        )
        raise HTTPException(status_code=401, detail="Unauthorized")

    token_ok = hmac.compare_digest(
        x_noor_token.encode("utf-8"),
        expected.encode("utf-8"),
    )
    if not token_ok:
        logger.warning(
            "noor/chat: invalid token from %s",
            request.client.host if request.client else "unknown",
        )
        raise HTTPException(status_code=401, detail="Unauthorized")

    # ── Input validation ──────────────────────────────────────────────────────
    if len(body.messages) > _MAX_MESSAGES:
        raise HTTPException(status_code=422, detail="Too many messages in context")

    for i, msg in enumerate(body.messages):
        if msg.role not in _VALID_ROLES:
            raise HTTPException(
                status_code=422,
                detail=f"Message {i}: invalid role '{msg.role}'",
            )
        if len(msg.content) > _MAX_MSG_CHARS:
            raise HTTPException(
                status_code=422,
                detail=f"Message {i}: content exceeds {_MAX_MSG_CHARS} characters",
            )

    # ── Rate limiting ─────────────────────────────────────────────────────────
    device_id = x_device_id.strip() or (request.client.host if request.client else "unknown")
    if not check_rate_limit(device_id):
        logger.warning("noor/chat: rate limit exceeded for device %.12s...", device_id)
        raise HTTPException(status_code=429, detail="Daily message limit reached")

    # ── Build message list ────────────────────────────────────────────────────
    messages = [{"role": m.role, "content": m.content} for m in body.messages]

    if not messages or messages[0]["role"] != "user":
        raise HTTPException(status_code=422, detail="First message must be from user")

    # ── Call LLM ──────────────────────────────────────────────────────────────
    try:
        content = await call_noor_llm(messages=messages, device_id=device_id)
        return NoorChatResponse(content=content)
    except RuntimeError as exc:
        logger.error("noor/chat: LLM error: %s", exc)
        return NoorChatResponse(
            content=None,
            error="Şu an bir teknik sorun oluştu. Biraz bekleyip tekrar dener misin?",
        )
