import asyncio
import logging

from openai import AsyncOpenAI

from app.config import get_settings
from app.schemas import LLMResponse, parse_llm_response

logger = logging.getLogger(__name__)

_client: AsyncOpenAI | None = None

FALLBACK_RESPONSE = LLMResponse(
    response_text=(
        "I'm sorry, I'm having a technical issue right now. "
        "Let me connect you with someone from our team."
    ),
    intent="handoff",
    lead_data={},
)

# Guard against runaway LLM output bloating TTS
MAX_RESPONSE_CHARS = 800


def get_openai_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        settings = get_settings()
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


async def get_llm_response(
    system_prompt: str,
    history: list[dict],
    call_sid: str = "",
    client_id: str = "",
) -> LLMResponse:
    """
    Send conversation history to LLM and return a validated LLMResponse.
    Falls back to a handoff response on timeout, API error, or parse failure.
    Never raises.
    """
    settings = get_settings()
    client = get_openai_client()
    log_ctx = f"[{client_id}/{call_sid}]"

    messages = [{"role": "system", "content": system_prompt}] + history

    try:
        async with asyncio.timeout(settings.llm_timeout):
            completion = await client.chat.completions.create(
                model=settings.llm_model,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.3,
                max_tokens=512,
            )
    except TimeoutError:
        logger.error("%s LLM timeout after %ds — using fallback", log_ctx, settings.llm_timeout)
        return FALLBACK_RESPONSE
    except Exception as exc:
        logger.exception("%s LLM API error: %s — using fallback", log_ctx, exc)
        return FALLBACK_RESPONSE

    raw = (completion.choices[0].message.content or "").strip()

    if not raw:
        logger.error("%s LLM returned empty content — using fallback", log_ctx)
        return FALLBACK_RESPONSE

    parsed = parse_llm_response(raw)

    if parsed is None:
        # Log full raw output (up to 500 chars) for debugging without crashing
        logger.error(
            "%s LLM response failed validation. raw=%s",
            log_ctx,
            raw[:500],
        )
        return FALLBACK_RESPONSE

    # Guard: truncate response_text if the LLM went overboard
    if len(parsed.response_text) > MAX_RESPONSE_CHARS:
        logger.warning(
            "%s LLM response_text truncated from %d chars",
            log_ctx,
            len(parsed.response_text),
        )
        parsed.response_text = parsed.response_text[:MAX_RESPONSE_CHARS]

    logger.info(
        "%s LLM intent=%s response_len=%d",
        log_ctx,
        parsed.intent,
        len(parsed.response_text),
    )
    return parsed
