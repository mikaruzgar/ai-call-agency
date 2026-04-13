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
    llm_timeout: int = 6

    @property
    def is_production(self) -> bool:
        return self.env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
