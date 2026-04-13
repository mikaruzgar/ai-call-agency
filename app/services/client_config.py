import logging
from pathlib import Path

import yaml

from app.config import get_settings
from app.schemas import ClientConfig

logger = logging.getLogger(__name__)

_cache: dict[str, ClientConfig] = {}


def load_client_config(client_id: str) -> ClientConfig | None:
    """
    Load per-client YAML config from the clients directory.
    Cached in memory after first load. Returns None if not found.
    """
    if client_id in _cache:
        return _cache[client_id]

    settings = get_settings()
    config_path = Path(settings.clients_dir) / f"{client_id}.yaml"

    if not config_path.exists():
        logger.error("Client config not found: %s", config_path)
        return None

    try:
        with config_path.open() as f:
            raw = yaml.safe_load(f)
        raw["client_id"] = client_id
        config = ClientConfig(**raw)
        _cache[client_id] = config
        logger.info("Loaded config for client: %s", client_id)
        return config
    except Exception as exc:
        logger.exception("Failed to load config for %s: %s", client_id, exc)
        return None


def reload_client_config(client_id: str) -> ClientConfig | None:
    """Force reload from disk, clearing cache."""
    _cache.pop(client_id, None)
    return load_client_config(client_id)


def build_system_prompt(config: ClientConfig) -> str:
    """Combine system prompt with FAQ context."""
    faq_block = ""
    if config.faqs:
        lines = ["Known FAQs (answer these directly):"]
        for entry in config.faqs:
            lines.append(f"Q: {entry.q}\nA: {entry.a}")
        faq_block = "\n\n" + "\n".join(lines)

    fields = ", ".join(config.lead_capture_fields)
    capture_instruction = (
        f"\n\nWhen capturing a lead, extract these fields if mentioned: {fields}."
    )

    format_instruction = """

Always respond with valid JSON in exactly this shape:
{
  "response_text": "<what you say to the caller>",
  "intent": "<faq|lead_capture|handoff|goodbye|unknown>",
  "lead_data": {"name": "", "email": "", "reason": ""}
}
Do not include any text outside the JSON object."""

    return config.system_prompt + faq_block + capture_instruction + format_instruction
