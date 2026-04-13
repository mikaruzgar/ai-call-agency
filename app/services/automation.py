import logging

import httpx

logger = logging.getLogger(__name__)


async def fire_n8n_webhook(
    webhook_url: str,
    payload: dict,
) -> None:
    """
    Fire-and-forget POST to an n8n webhook.
    Logs failures but never raises — caller should not block on this.
    """
    if not webhook_url:
        logger.debug("No n8n webhook configured, skipping.")
        return

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(webhook_url, json=payload)
            if resp.status_code >= 400:
                logger.error(
                    "n8n webhook returned %d for %s", resp.status_code, webhook_url
                )
            else:
                logger.info("n8n webhook fired: %s → %d", webhook_url, resp.status_code)
    except Exception as exc:
        logger.exception("n8n webhook failed: %s", exc)


def build_call_summary_payload(
    call_id: str,
    client_id: str,
    caller_number: str,
    transcript: list[dict],
    lead_data: dict,
    handoff_triggered: bool,
    status: str,
) -> dict:
    """Build the standard payload sent to n8n on call completion."""
    turns_text = "\n".join(
        f"[{t['role'].upper()}] {t['content']}" for t in transcript
    )
    return {
        "call_id": call_id,
        "client_id": client_id,
        "caller_number": caller_number,
        "status": status,
        "handoff_triggered": handoff_triggered,
        "lead_captured": bool(lead_data),
        "lead_data": lead_data,
        "transcript": turns_text,
        "turn_count": len(transcript),
    }
