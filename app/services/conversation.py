import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# In-memory conversation history keyed by Twilio CallSid.
# Acceptable for MVP: calls are short-lived. Replace with Redis for multi-instance.
_conversations: dict[str, list[dict]] = {}


@dataclass
class ConversationState:
    call_sid: str
    client_id: str
    turn_count: int = 0
    consecutive_stt_failures: int = 0  # reset to 0 on any successful STT result
    handoff_triggered: bool = False
    lead_captured: bool = False
    history: list[dict] = field(default_factory=list)


_states: dict[str, ConversationState] = {}


def init_conversation(call_sid: str, client_id: str, greeting: str) -> ConversationState:
    """Initialize state for a new call."""
    state = ConversationState(call_sid=call_sid, client_id=client_id)
    _states[call_sid] = state
    logger.info("Conversation started: %s / client=%s", call_sid, client_id)
    return state


def get_state(call_sid: str) -> ConversationState | None:
    return _states.get(call_sid)


def add_turn(call_sid: str, role: str, text: str) -> int:
    """
    Append a turn to in-memory history.
    Returns the new turn index.
    """
    state = _states.get(call_sid)
    if state is None:
        logger.warning("add_turn called for unknown call_sid: %s", call_sid)
        return 0

    state.history.append({"role": role, "content": text})
    state.turn_count += 1
    return state.turn_count


def get_history(call_sid: str) -> list[dict]:
    state = _states.get(call_sid)
    return state.history if state else []


def mark_handoff(call_sid: str) -> None:
    state = _states.get(call_sid)
    if state:
        state.handoff_triggered = True


def mark_lead_captured(call_sid: str) -> None:
    state = _states.get(call_sid)
    if state:
        state.lead_captured = True


def cleanup(call_sid: str) -> ConversationState | None:
    """Remove state from memory after call ends."""
    return _states.pop(call_sid, None)
