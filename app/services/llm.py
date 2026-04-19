import asyncio
import logging

import anthropic

from app.config import get_settings
from app.schemas import LLMResponse, parse_llm_response

logger = logging.getLogger(__name__)

_client: anthropic.AsyncAnthropic | None = None

_DEFAULT_FALLBACK_TEXT = (
    "I'm sorry, I'm having a technical issue right now. "
    "Let me connect you with someone from our team."
)


def _make_fallback(text: str | None = None) -> LLMResponse:
    return LLMResponse(
        response_text=text or _DEFAULT_FALLBACK_TEXT,
        intent="handoff",
        lead_data={},
    )

# Guard against runaway LLM output bloating TTS
MAX_RESPONSE_CHARS = 800


def get_anthropic_client() -> anthropic.AsyncAnthropic:
    global _client
    if _client is None:
        settings = get_settings()
        _client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
    return _client


async def get_llm_response(
    system_prompt: str,
    history: list[dict],
    call_sid: str = "",
    client_id: str = "",
    fallback_text: str | None = None,
) -> LLMResponse:
    """
    Send conversation history to Claude and return a validated LLMResponse.
    Falls back to a handoff response on timeout, API error, or parse failure.
    Never raises.

    Anthropic note: system prompt is passed as the top-level `system` param,
    not as a message. History must contain only user/assistant roles.
    """
    settings = get_settings()
    client = get_anthropic_client()
    log_ctx = f"[{client_id}/{call_sid}]"

    # Anthropic requires alternating user/assistant turns and rejects empty history.
    # If history is somehow empty, send a minimal bootstrap user message.
    messages = history if history else [{"role": "user", "content": "Hello"}]

    try:
        async with asyncio.timeout(settings.llm_timeout):
            response = await client.messages.create(
                model=settings.llm_model,
                system=system_prompt,
                messages=messages,
                max_tokens=512,
                temperature=0.3,
            )
    except TimeoutError:
        logger.error("%s LLM timeout after %ds — using fallback", log_ctx, settings.llm_timeout)
        return _make_fallback(fallback_text)
    except anthropic.APIStatusError as exc:
        logger.error("%s Anthropic API error %d: %s — using fallback", log_ctx, exc.status_code, exc.message)
        return _make_fallback(fallback_text)
    except Exception as exc:
        logger.exception("%s LLM call failed: %s — using fallback", log_ctx, exc)
        return _make_fallback(fallback_text)

    # Extract text from the first content block
    raw = ""
    if response.content and hasattr(response.content[0], "text"):
        raw = response.content[0].text.strip()

    if not raw:
        logger.error("%s LLM returned empty content — using fallback", log_ctx)
        return _make_fallback(fallback_text)

    parsed = parse_llm_response(raw)

    if parsed is None:
        logger.error("%s LLM response failed validation. raw=%s", log_ctx, raw[:500])
        return _make_fallback(fallback_text)

    if len(parsed.response_text) > MAX_RESPONSE_CHARS:
        logger.warning(
            "%s LLM response_text truncated from %d chars",
            log_ctx,
            len(parsed.response_text),
        )
        parsed.response_text = parsed.response_text[:MAX_RESPONSE_CHARS]

    logger.info(
        "%s LLM intent=%s response_len=%d model=%s",
        log_ctx,
        parsed.intent,
        len(parsed.response_text),
        response.model,
    )
    return parsed
