import logging
import time
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# In-memory conversation state keyed by Twilio CallSid.
# Acceptable for single-instance deploys: calls are short-lived.
# Replace with Redis for multi-worker or multi-instance deployments.

# Maximum age of a state entry before it is eligible for eviction.
# Twilio calls are capped at 4 hours; 6 hours is a safe upper bound.
_STATE_TTL_SECONDS = 6 * 3600

# How many new state entries trigger a sweep of stale entries.
# Keeps memory bounded without a background thread.
_GC_EVERY_N_INITS = 50
_gc_counter = 0


@dataclass
class ConversationState:
    call_sid: str
    client_id: str
    turn_count: int = 0
    consecutive_stt_failures: int = 0  # reset to 0 on any successful STT result
    handoff_triggered: bool = False
    lead_captured: bool = False
    history: list[dict] = field(default_factory=list)
    created_at: float = field(default_factory=time.monotonic)


_states: dict[str, ConversationState] = {}


def _gc_stale_states() -> None:
    """Evict states older than _STATE_TTL_SECONDS. Called periodically from init."""
    cutoff = time.monotonic() - _STATE_TTL_SECONDS
    stale = [sid for sid, s in _states.items() if s.created_at < cutoff]
    for sid in stale:
        logger.warning("GC: evicting stale state for call_sid=%s (no status callback received)", sid)
        _states.pop(sid, None)


def init_conversation(call_sid: str, client_id: str, greeting: str) -> ConversationState:
    """Initialize state for a new call. Periodically sweeps stale entries."""
    global _gc_counter
    _gc_counter += 1
    if _gc_counter >= _GC_EVERY_N_INITS:
        _gc_counter = 0
        _gc_stale_states()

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
