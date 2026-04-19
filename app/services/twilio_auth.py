"""
Twilio webhook signature validation.

In production (ENV=production), every request to /call/* must carry a valid
X-Twilio-Signature header. In development the check is skipped so local curl
tests work without signing.

Proxy-aware URL reconstruction
───────────────────────────────
Twilio signs the full public URL it POSTed to (e.g. https://app.railway.app/call/inbound?…).
Behind Railway / Render, the ASGI app sees the internal address (http://0.0.0.0:8000/…).
If BASE_URL is set in config, we swap the scheme+host with the public value before
running the validator — this is the recommended pattern from Twilio's own docs.
"""
import logging
from urllib.parse import urlparse, urlunparse

from fastapi import HTTPException, Request
from twilio.request_validator import RequestValidator

from app.config import get_settings

logger = logging.getLogger(__name__)


def _canonical_url(request: Request, base_url: str) -> str:
    """
    Return the URL that Twilio signed.

    If BASE_URL is configured, replace the scheme + host in the incoming
    request URL with the public-facing values. This corrects the URL when
    the app is running behind a reverse proxy.
    """
    raw = str(request.url)
    if not base_url:
        return raw

    parsed_req = urlparse(raw)
    parsed_base = urlparse(base_url)
    canonical = urlunparse((
        parsed_base.scheme,
        parsed_base.netloc,
        parsed_req.path,
        parsed_req.params,
        parsed_req.query,
        "",  # fragment — never included in Twilio signatures
    ))
    return canonical


async def require_twilio_signature(request: Request) -> None:
    """
    FastAPI dependency. Validates the Twilio request signature.
    Raises HTTP 403 if invalid in production; logs a warning and passes in dev.
    """
    settings = get_settings()

    if not settings.is_production:
        logger.debug(
            "Twilio signature validation skipped (ENV=%s). "
            "Set ENV=production to enforce.",
            settings.env,
        )
        return

    if not settings.twilio_auth_token:
        # Startup validation should have already caught this; treat any
        # runtime bypass attempt as a hard security failure rather than a
        # warning that silently passes every unauthenticated request through.
        logger.critical(
            "TWILIO_AUTH_TOKEN not set in production — rejecting all /call/* requests. "
            "This endpoint is locked until the token is configured."
        )
        raise HTTPException(status_code=403, detail="Service misconfigured")

    signature = request.headers.get("X-Twilio-Signature", "")
    if not signature:
        logger.warning(
            "Missing X-Twilio-Signature from %s",
            request.client.host if request.client else "unknown",
        )
        raise HTTPException(status_code=403, detail="Missing Twilio signature")

    canonical = _canonical_url(request, settings.base_url)
    form = await request.form()
    params = dict(form)

    validator = RequestValidator(settings.twilio_auth_token)
    valid = validator.validate(canonical, params, signature)

    if not valid:
        logger.error(
            "Twilio signature validation FAILED — canonical_url=%s client=%s",
            canonical,
            request.client.host if request.client else "unknown",
        )
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")

    logger.debug("Twilio signature valid for %s", canonical)
