"""
Call webhook endpoints.

All four endpoints are Twilio webhook targets. They receive form-encoded
POST bodies from Twilio and return TwiML (application/xml).

Dependency chain per request:
  require_twilio_signature  →  validated (or skipped in dev)
  get_db                    →  async DB session

client_id safety
─────────────────
client_id is a URL query parameter that maps directly to a YAML file path.
It is validated against a strict allowlist regex before any file access.
Values outside [a-z0-9_]{1..50} are rejected with a safe TwiML error message.

Absolute callback URLs
──────────────────────
TwiML must contain absolute URLs for Twilio to POST back to.
Behind Railway / Render, request.url is the internal address.
We use settings.base_url (public-facing URL) when building callback URLs.
Falls back to request.base_url (works for local dev / ngrok).
"""
import asyncio
import logging
import re
import time
from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Request, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db import get_db
from app.models import Call, Lead, Turn
from app.schemas import TwilioGather, TwilioInbound, TwilioStatus
from app.services.automation import build_call_summary_payload, fire_n8n_webhook
from app.services.client_config import build_system_prompt, load_client_config
from app.services.conversation import (
    add_turn,
    cleanup,
    get_history,
    get_state,
    init_conversation,
    mark_handoff,
    mark_lead_captured,
)
from app.services.llm import get_llm_response
from app.services.twilio_auth import require_twilio_signature
from app.services.twilio_voice import (
    twiml_gather,
    twiml_greeting,
    twiml_say_and_hangup,
    twiml_transfer,
)

logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/call",
    tags=["calls"],
    dependencies=[Depends(require_twilio_signature)],
)

_TWIML = "application/xml"
_GENERIC_ERROR = (
    "<Response><Say>Sorry, something went wrong. Please try again later."
    "</Say><Hangup/></Response>"
)
_UNCONFIGURED = (
    "<Response><Say>This number is not currently configured. Goodbye.</Say>"
    "<Hangup/></Response>"
)

# Allowlist: lowercase letters, digits, underscores, 1–50 chars.
# Prevents path traversal (e.g. client_id=../../../etc/passwd).
_CLIENT_ID_RE = re.compile(r"^[a-z0-9_]{1,50}$")


def _xml(twiml: str) -> Response:
    return Response(content=twiml, media_type=_TWIML)


def _is_valid_client_id(client_id: str) -> bool:
    return bool(_CLIENT_ID_RE.match(client_id))


def _gather_url(request: Request, client_id: str) -> str:
    """
    Build the absolute URL for the /call/gather Twilio callback.

    Prefers BASE_URL (settings) → falls back to request.base_url.
    request.base_url is the scheme+host of the incoming request, which is
    correct for local dev and ngrok but wrong behind Railway/Render without
    BASE_URL configured.
    """
    settings = get_settings()
    base = settings.base_url.rstrip("/") if settings.base_url else str(request.base_url).rstrip("/")
    return f"{base}/call/gather?client_id={client_id}"


async def _get_call(db: AsyncSession, call_sid: str) -> Call | None:
    """Fetch a Call row by Twilio CallSid. Returns None if not found."""
    result = await db.execute(select(Call).where(Call.twilio_call_sid == call_sid))
    return result.scalar_one_or_none()


async def _persist_turn(
    db: AsyncSession,
    call_id: str,
    turn_index: int,
    role: str,
    text: str,
    intent: str | None = None,
    latency_ms: int | None = None,
) -> None:
    """Write a single Turn row. Logs and swallows DB errors — never crashes a call."""
    try:
        db.add(Turn(
            call_id=call_id,
            turn_index=turn_index,
            role=role,
            text=text,
            intent=intent,
            latency_ms=latency_ms,
        ))
        await db.commit()
    except Exception as exc:
        logger.exception("DB turn write failed (call continues): %s", exc)


# ── /call/inbound ─────────────────────────────────────────────────────────────

@router.post("/inbound")
async def inbound(
    request: Request,
    client_id: str = Query(..., description="Client identifier mapped to this Twilio number"),
    db: AsyncSession = Depends(get_db),
):
    """
    Entry point for all inbound calls.
    Twilio hits this URL when a caller dials the assigned number.
    """
    # Validate client_id before any file access
    if not _is_valid_client_id(client_id):
        logger.warning("Rejected invalid client_id format: %r", client_id[:100])
        return _xml(_UNCONFIGURED)

    form = await request.form()
    payload = TwilioInbound(
        CallSid=form.get("CallSid", ""),
        From=form.get("From", ""),
        To=form.get("To", ""),
        CallStatus=form.get("CallStatus", ""),
    )
    log = f"[{client_id}/{payload.CallSid}]"
    logger.info("%s Inbound call from %s", log, payload.From)

    config = load_client_config(client_id)
    if config is None:
        logger.error("%s Unknown client_id — rejecting call", log)
        return _xml(_UNCONFIGURED)

    try:
        call = Call(
            client_id=client_id,
            twilio_call_sid=payload.CallSid,
            caller_number=payload.From,
            status="active",
        )
        db.add(call)
        await db.commit()
    except Exception as exc:
        logger.exception("%s Failed to persist call record: %s", log, exc)
        # Continue — don't reject the caller over a DB write failure

    init_conversation(payload.CallSid, client_id, config.greeting)

    gather_url = _gather_url(request, client_id)
    logger.info("%s Returning greeting TwiML (gather_url=%s)", log, gather_url)
    return _xml(twiml_greeting(config, gather_url))


# ── /call/gather ──────────────────────────────────────────────────────────────

@router.post("/gather")
async def gather(
    request: Request,
    client_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Handles STT result from Twilio <Gather>.
    Runs LLM, routes by intent, returns next TwiML action.
    """
    if not _is_valid_client_id(client_id):
        logger.warning("Rejected invalid client_id on gather: %r", client_id[:100])
        return _xml(_GENERIC_ERROR)

    form = await request.form()
    payload = TwilioGather(
        CallSid=form.get("CallSid", ""),
        From=form.get("From", ""),
        To=form.get("To", ""),
        SpeechResult=form.get("SpeechResult", ""),
        Confidence=form.get("Confidence", "0"),
    )
    log = f"[{client_id}/{payload.CallSid}]"

    config = load_client_config(client_id)
    state = get_state(payload.CallSid)

    if config is None or state is None:
        logger.error("%s Missing config or state on gather — returning error TwiML", log)
        return _xml(_GENERIC_ERROR)

    gather_url = _gather_url(request, client_id)
    speech = payload.SpeechResult.strip()

    try:
        confidence = float(payload.Confidence or 0)
    except ValueError:
        confidence = 0.0

    logger.info(
        "%s Gather received: confidence=%.2f speech_len=%d",
        log, confidence, len(speech),
    )

    # ── STT failure: empty or low confidence ─────────────────────────────────
    if not speech or confidence < 0.4:
        state.consecutive_stt_failures += 1
        logger.warning(
            "%s STT failure #%d: empty=%s conf=%.2f",
            log, state.consecutive_stt_failures, not speech, confidence,
        )
        if state.consecutive_stt_failures >= 2:
            logger.warning("%s Two consecutive STT failures — triggering handoff", log)
            mark_handoff(payload.CallSid)
            return _xml(twiml_transfer(config, config.handoff_phrase))
        return _xml(twiml_gather(config, config.retry_message, gather_url))

    # Good STT — reset consecutive failure counter
    state.consecutive_stt_failures = 0

    # ── Max turns guard ───────────────────────────────────────────────────────
    if state.turn_count >= config.max_turns:
        logger.info("%s Max turns (%d) reached — ending call", log, config.max_turns)
        return _xml(twiml_say_and_hangup(config, config.max_turns_message))

    # ── Persist user turn ─────────────────────────────────────────────────────
    user_turn_index = add_turn(payload.CallSid, "user", speech)
    call = await _get_call(db, payload.CallSid)
    if call:
        await _persist_turn(db, call.id, user_turn_index, "user", speech)

    # ── LLM call ──────────────────────────────────────────────────────────────
    system_prompt = build_system_prompt(config)
    history = get_history(payload.CallSid)
    t0 = time.monotonic()
    llm_result = await get_llm_response(
        system_prompt,
        history,
        call_sid=payload.CallSid,
        client_id=client_id,
        fallback_text=config.fallback_message,
    )
    latency_ms = int((time.monotonic() - t0) * 1000)
    logger.info("%s LLM latency=%dms intent=%s", log, latency_ms, llm_result.intent)

    # ── Persist assistant turn ────────────────────────────────────────────────
    assistant_turn_index = add_turn(payload.CallSid, "assistant", llm_result.response_text)
    if call:
        await _persist_turn(
            db, call.id, assistant_turn_index, "assistant",
            llm_result.response_text, llm_result.intent, latency_ms,
        )

    # ── Intent routing ────────────────────────────────────────────────────────
    intent = llm_result.intent

    if intent == "handoff":
        logger.info("%s Handoff triggered by LLM", log)
        mark_handoff(payload.CallSid)
        return _xml(twiml_transfer(config, llm_result.response_text))

    if intent == "goodbye":
        logger.info("%s Goodbye intent — ending call", log)
        return _xml(twiml_say_and_hangup(config, llm_result.response_text))

    if intent == "lead_capture" and llm_result.lead_data:
        logger.info("%s Lead capture intent — persisting lead data", log)
        mark_lead_captured(payload.CallSid)
        if call:
            try:
                lead = Lead(
                    call_id=call.id,
                    client_id=client_id,
                    caller_phone=payload.From,
                    name=llm_result.lead_data.get("name"),
                    email=llm_result.lead_data.get("email"),
                    notes=llm_result.lead_data.get("reason", ""),
                )
                db.add(lead)
                call.lead_captured = True
                await db.commit()
            except Exception as exc:
                logger.exception("%s Lead DB write failed (call continues): %s", log, exc)

    return _xml(twiml_gather(config, llm_result.response_text, gather_url))


# ── /call/status ──────────────────────────────────────────────────────────────

@router.post("/status")
async def status(
    request: Request,
    background_tasks: BackgroundTasks,
    client_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Twilio status callback — fires when a call ends for any reason.
    Updates call record and triggers n8n webhook as a background task.
    """
    if not _is_valid_client_id(client_id):
        logger.warning("Rejected invalid client_id on status: %r", client_id[:100])
        return Response(content="", status_code=204)

    form = await request.form()
    payload = TwilioStatus(
        CallSid=form.get("CallSid", ""),
        CallStatus=form.get("CallStatus", ""),
        From=form.get("From", ""),
    )
    log = f"[{client_id}/{payload.CallSid}]"
    logger.info("%s Status callback: %s", log, payload.CallStatus)

    final_status = (
        "failed"
        if payload.CallStatus in ("failed", "busy", "no-answer", "canceled")
        else "completed"
    )

    state = cleanup(payload.CallSid)
    config = load_client_config(client_id)

    call = await _get_call(db, payload.CallSid)
    if call:
        try:
            call.status = final_status
            call.ended_at = datetime.now(timezone.utc)
            if state:
                call.handoff_triggered = state.handoff_triggered
                call.lead_captured = state.lead_captured
            await db.commit()
        except Exception as exc:
            logger.exception("%s Failed to update call status in DB: %s", log, exc)

    # Fire n8n webhook via BackgroundTasks — guaranteed to run before response
    # is fully sent; not subject to garbage collection like asyncio.create_task.
    if config and state and config.n8n_webhook_url:
        webhook_payload = build_call_summary_payload(
            call_id=call.id if call else payload.CallSid,
            client_id=client_id,
            caller_number=payload.From,
            transcript=state.history,
            lead_data={},
            handoff_triggered=state.handoff_triggered,
            status=final_status,
        )
        background_tasks.add_task(fire_n8n_webhook, config.n8n_webhook_url, webhook_payload)
        logger.info("%s n8n webhook queued as background task", log)

    return Response(content="", status_code=204)


# ── /call/transfer ────────────────────────────────────────────────────────────

@router.post("/transfer")
async def transfer(
    request: Request,
    client_id: str = Query(...),
):
    """
    On-demand transfer endpoint. Returns handoff TwiML immediately.
    Can be triggered mid-call by external systems (e.g. a supervisor dashboard).
    """
    if not _is_valid_client_id(client_id):
        logger.warning("Rejected invalid client_id on transfer: %r", client_id[:100])
        return _xml(_UNCONFIGURED)

    log = f"[{client_id}]"
    config = load_client_config(client_id)
    if config is None:
        logger.error("%s Transfer requested but client config not found", log)
        return _xml(
            "<Response><Say>Transfer unavailable. Goodbye.</Say><Hangup/></Response>"
        )
    logger.info("%s Manual transfer triggered", log)
    return _xml(twiml_transfer(config, config.handoff_phrase))
