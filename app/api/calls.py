import asyncio
import logging
import time
from typing import Annotated

from fastapi import APIRouter, Depends, Form, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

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
from app.services.twilio_voice import (
    twiml_gather,
    twiml_greeting,
    twiml_say_and_hangup,
    twiml_transfer,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/call", tags=["calls"])

TWIML_CONTENT_TYPE = "application/xml"


def xml_response(twiml: str) -> Response:
    return Response(content=twiml, media_type=TWIML_CONTENT_TYPE)


# ── /call/inbound ─────────────────────────────────────────────────────────────

@router.post("/inbound")
async def inbound(
    request: Request,
    client_id: str = Query(..., description="Client identifier from Twilio number config"),
    db: AsyncSession = Depends(get_db),
):
    """
    Entry point for all inbound calls.
    Twilio hits this URL when a caller dials the number.
    """
    form = await request.form()
    payload = TwilioInbound(
        CallSid=form.get("CallSid", ""),
        From=form.get("From", ""),
        To=form.get("To", ""),
        CallStatus=form.get("CallStatus", ""),
    )

    config = load_client_config(client_id)
    if config is None:
        logger.error("Unknown client_id on inbound: %s", client_id)
        fallback = "<Response><Say>This number is not configured. Goodbye.</Say><Hangup/></Response>"
        return xml_response(fallback)

    # Persist call record
    call = Call(
        client_id=client_id,
        twilio_call_sid=payload.CallSid,
        caller_number=payload.From,
        status="active",
    )
    db.add(call)
    await db.commit()

    # Initialize in-memory conversation state
    init_conversation(payload.CallSid, client_id, config.greeting)

    gather_url = str(request.url_for("gather")) + f"?client_id={client_id}"
    twiml = twiml_greeting(config, gather_url)
    return xml_response(twiml)


# ── /call/gather ──────────────────────────────────────────────────────────────

@router.post("/gather")
async def gather(
    request: Request,
    client_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Handles STT result from Twilio <Gather>.
    Runs LLM, determines intent, and returns next TwiML action.
    """
    form = await request.form()
    payload = TwilioGather(
        CallSid=form.get("CallSid", ""),
        From=form.get("From", ""),
        To=form.get("To", ""),
        SpeechResult=form.get("SpeechResult", ""),
        Confidence=form.get("Confidence", "0"),
    )

    config = load_client_config(client_id)
    state = get_state(payload.CallSid)

    if config is None or state is None:
        return xml_response(
            "<Response><Say>Sorry, something went wrong. Goodbye.</Say><Hangup/></Response>"
        )

    gather_url = str(request.url_for("gather")) + f"?client_id={client_id}"
    speech = payload.SpeechResult.strip()
    confidence = float(payload.Confidence or 0)

    # ── STT failure: empty or very low confidence ──────────────────────────
    if not speech or confidence < 0.4:
        state.turn_count += 1
        if state.turn_count >= 2:
            # Second failure — hand off rather than loop
            mark_handoff(payload.CallSid)
            return xml_response(twiml_transfer(config, config.handoff_phrase))
        return xml_response(
            twiml_gather(
                config,
                "I'm sorry, I didn't catch that. Could you repeat?",
                gather_url,
                reprompt=False,
            )
        )

    # ── Max turns guard ────────────────────────────────────────────────────
    if state.turn_count >= config.max_turns:
        mark_handoff(payload.CallSid)
        return xml_response(
            twiml_say_and_hangup(
                config,
                "I'll have someone from our team follow up with you shortly. Thank you for calling.",
            )
        )

    # ── Log user turn ──────────────────────────────────────────────────────
    turn_index = add_turn(payload.CallSid, "user", speech)
    db.add(Turn(
        call_id=_get_call_id_sync(db, payload.CallSid),  # resolved below
        turn_index=turn_index,
        role="user",
        text=speech,
    ))

    # ── LLM call ───────────────────────────────────────────────────────────
    system_prompt = build_system_prompt(config)
    history = get_history(payload.CallSid)
    t0 = time.monotonic()
    llm_result = await get_llm_response(system_prompt, history)
    latency_ms = int((time.monotonic() - t0) * 1000)

    # ── Log assistant turn ─────────────────────────────────────────────────
    assistant_index = add_turn(payload.CallSid, "assistant", llm_result.response_text)

    # Persist both turns (best-effort — don't crash call on DB error)
    try:
        call = await _get_call(db, payload.CallSid)
        if call:
            db.add(Turn(
                call_id=call.id,
                turn_index=turn_index,
                role="user",
                text=speech,
            ))
            db.add(Turn(
                call_id=call.id,
                turn_index=assistant_index,
                role="assistant",
                text=llm_result.response_text,
                intent=llm_result.intent,
                latency_ms=latency_ms,
            ))
            await db.commit()
    except Exception as exc:
        logger.exception("DB write failed for turn (call continues): %s", exc)

    # ── Intent routing ─────────────────────────────────────────────────────
    intent = llm_result.intent

    if intent == "handoff":
        mark_handoff(payload.CallSid)
        return xml_response(twiml_transfer(config, llm_result.response_text))

    if intent == "goodbye":
        return xml_response(twiml_say_and_hangup(config, llm_result.response_text))

    if intent == "lead_capture" and llm_result.lead_data:
        mark_lead_captured(payload.CallSid)
        try:
            call = await _get_call(db, payload.CallSid)
            if call:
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
            logger.exception("Lead capture DB write failed: %s", exc)

    # Default: continue conversation
    return xml_response(
        twiml_gather(config, llm_result.response_text, gather_url)
    )


# ── /call/status ──────────────────────────────────────────────────────────────

@router.post("/status")
async def status(
    request: Request,
    client_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Twilio status callback — fires when a call ends.
    Updates call record and triggers n8n webhook.
    """
    form = await request.form()
    payload = TwilioStatus(
        CallSid=form.get("CallSid", ""),
        CallStatus=form.get("CallStatus", ""),
        From=form.get("From", ""),
    )

    config = load_client_config(client_id)
    state = cleanup(payload.CallSid)  # remove from memory

    final_status = "completed"
    if payload.CallStatus in ("failed", "busy", "no-answer", "canceled"):
        final_status = "failed"

    call = await _get_call(db, payload.CallSid)
    if call:
        from datetime import datetime, timezone
        call.status = final_status
        call.ended_at = datetime.now(timezone.utc)
        if state:
            call.handoff_triggered = state.handoff_triggered
            call.lead_captured = state.lead_captured
        await db.commit()

    # Fire n8n webhook (non-blocking)
    if config and state:
        payload_data = build_call_summary_payload(
            call_id=call.id if call else payload.CallSid,
            client_id=client_id,
            caller_number=payload.From,
            transcript=state.history,
            lead_data={},
            handoff_triggered=state.handoff_triggered,
            status=final_status,
        )
        asyncio.create_task(
            fire_n8n_webhook(config.n8n_webhook_url, payload_data)
        )
        if call and not config.n8n_webhook_url:
            pass  # nothing to fire
        elif call and config.n8n_webhook_url:
            pass  # task already created above

    return Response(content="", status_code=204)


# ── /call/transfer ────────────────────────────────────────────────────────────

@router.post("/transfer")
async def transfer(
    request: Request,
    client_id: str = Query(...),
):
    """
    Manual transfer endpoint — can be called mid-call to immediately
    route the caller to a human. Returns transfer TwiML.
    """
    config = load_client_config(client_id)
    if config is None:
        return xml_response(
            "<Response><Say>Transfer unavailable. Goodbye.</Say><Hangup/></Response>"
        )
    return xml_response(twiml_transfer(config, config.handoff_phrase))


# ── Helpers ───────────────────────────────────────────────────────────────────

async def _get_call(db: AsyncSession, call_sid: str) -> Call | None:
    from sqlalchemy import select
    result = await db.execute(select(Call).where(Call.twilio_call_sid == call_sid))
    return result.scalar_one_or_none()


def _get_call_id_sync(db: AsyncSession, call_sid: str) -> str:
    # Placeholder — actual ID resolved in async context above
    return call_sid
