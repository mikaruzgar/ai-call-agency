"""
Twilio webhook signature validation.

In production (ENV=production), every call to /call/* must include
a valid X-Twilio-Signature header. In development, validation is skipped
so local curl tests and ngrok work without signing.
"""
import logging

from fastapi import HTTPException, Request
from twilio.request_validator import RequestValidator

from app.config import get_settings

logger = logging.getLogger(__name__)


async def require_twilio_signature(request: Request) -> None:
    """
    FastAPI dependency. Validates the Twilio request signature.
    Raises HTTP 403 if invalid in production; skips in development.
    """
    settings = get_settings()

    if not settings.is_production:
        return

    if not settings.twilio_auth_token:
        logger.warning("TWILIO_AUTH_TOKEN not set — skipping signature validation")
        return

    signature = request.headers.get("X-Twilio-Signature", "")
    if not signature:
        logger.warning("Missing X-Twilio-Signature on request from %s", request.client)
        raise HTTPException(status_code=403, detail="Missing Twilio signature")

    # Twilio signs the full public URL + sorted POST params
    url = str(request.url)
    form = await request.form()
    params = dict(form)

    validator = RequestValidator(settings.twilio_auth_token)
    valid = validator.validate(url, params, signature)

    if not valid:
        logger.error(
            "Twilio signature validation FAILED — url=%s sig=%s",
            url,
            signature[:16] + "...",
        )
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")
