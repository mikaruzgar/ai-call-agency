from pydantic import BaseModel, Field


# ── Twilio webhook payloads (form-encoded, parsed manually) ──────────────────

class TwilioInbound(BaseModel):
    CallSid: str
    From: str
    To: str
    CallStatus: str = ""


class TwilioGather(BaseModel):
    CallSid: str
    From: str
    To: str
    SpeechResult: str = ""
    Confidence: str = "0"


class TwilioStatus(BaseModel):
    CallSid: str
    CallStatus: str
    From: str = ""
    To: str = ""


# ── LLM structured output ─────────────────────────────────────────────────────

class LLMResponse(BaseModel):
    """Expected JSON shape returned by the LLM."""
    response_text: str = Field(..., description="What the assistant says to the caller")
    intent: str = Field(
        ...,
        description="One of: faq | lead_capture | handoff | goodbye | unknown"
    )
    lead_data: dict[str, str] = Field(
        default_factory=dict,
        description="Any lead fields extracted: name, email, reason"
    )


SAFE_INTENTS = {"faq", "lead_capture", "handoff", "goodbye", "unknown"}


def parse_llm_response(raw: str) -> LLMResponse | None:
    """
    Parse and validate LLM JSON output.
    Strips markdown code fences if present (Claude sometimes wraps JSON in ```json```).
    Returns None if the response cannot be safely parsed.
    """
    import json, re
    text = raw.strip()
    # Strip ```json ... ``` or ``` ... ``` fences
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    text = text.strip()
    try:
        data = json.loads(text)
        parsed = LLMResponse(**data)
        if parsed.intent not in SAFE_INTENTS:
            parsed.intent = "unknown"
        return parsed
    except Exception:
        return None


# ── Noor chat proxy ───────────────────────────────────────────────────────────

class NoorChatMessage(BaseModel):
    role: str  # 'user' | 'assistant'
    content: str


class NoorChatRequest(BaseModel):
    messages: list[NoorChatMessage]
    client_id: str = ""  # device UUID for rate-limiting (not stored)


class NoorChatResponse(BaseModel):
    content: str | None = None
    error: str | None = None


# ── Per-client config schema ──────────────────────────────────────────────────

class FAQEntry(BaseModel):
    q: str
    a: str


class ClientConfig(BaseModel):
    client_id: str
    name: str
    greeting: str
    system_prompt: str
    faqs: list[FAQEntry] = []
    max_turns: int = 10
    handoff_number: str = ""
    handoff_phrase: str = "Please hold while I connect you with our team."
    lead_capture_fields: list[str] = ["name", "phone", "reason"]
    n8n_webhook_url: str = ""
    language: str = "en-US"
    voice: str = "Polly.Joanna"
    stt_language: str = "en-US"
    # Configurable in-call messages — override per client in YAML
    retry_message: str = "I'm sorry, I didn't catch that. Could you repeat?"
    max_turns_message: str = (
        "I'll have someone from our team follow up with you shortly. "
        "Thank you for calling."
    )
    transfer_unavailable_message: str = (
        "Our team is currently unavailable. We will follow up with you shortly."
    )
    fallback_message: str = (
        "I'm sorry, I'm having a technical issue right now. "
        "Let me connect you with someone from our team."
    )
