from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite+aiosqlite:///./calls.db"
    anthropic_api_key: str
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    n8n_base_url: str = ""
    clients_dir: str = "./clients"
    env: str = "development"
    llm_model: str = "claude-haiku-4-5-20251001"
    # Twilio's voice webhook timeout is 5 s. Keep LLM timeout strictly below
    # that so the fallback TwiML is returned before Twilio gives up and retries.
    llm_timeout: int = 4
    noor_chat_token: str = ""

    # Public-facing URL of this service, e.g. "https://your-app.railway.app".
    # Required in production:
    #   1. Used to build absolute Twilio callback URLs embedded in TwiML.
    #      Without this, Railway/Render returns internal addresses to Twilio.
    #   2. Used to reconstruct the canonical URL for Twilio signature validation.
    #      Twilio signs the public URL; behind a proxy request.url is internal.
    base_url: str = ""

    @property
    def is_production(self) -> bool:
        return self.env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
