import asyncio
import logging

from openai import AsyncOpenAI

from app.config import get_settings
from app.schemas import LLMResponse, parse_llm_response

logger = logging.getLogger(__name__)

_client: AsyncOpenAI | None = None

FALLBACK_RESPONSE = LLMResponse(
    response_text="I'm sorry, I'm having a technical issue right now. Let me connect you with someone from our team.",
    intent="handoff",
    lead_data={},
)


def get_openai_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        settings = get_settings()
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


async def get_llm_response(
    system_prompt: str,
    history: list[dict],
) -> LLMResponse:
    """
    Send conversation history to LLM and return a parsed LLMResponse.
    Falls back to handoff on timeout or parse failure.
    """
    settings = get_settings()
    client = get_openai_client()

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
        logger.error("LLM timeout after %ds", settings.llm_timeout)
        return FALLBACK_RESPONSE
    except Exception as exc:
        logger.exception("LLM call failed: %s", exc)
        return FALLBACK_RESPONSE

    raw = completion.choices[0].message.content or ""
    parsed = parse_llm_response(raw)

    if parsed is None:
        logger.error("LLM response failed validation. Raw: %s", raw[:300])
        return FALLBACK_RESPONSE

    logger.info("LLM intent=%s text_len=%d", parsed.intent, len(parsed.response_text))
    return parsed
