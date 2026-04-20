from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    app_name: str = "Support Ticket Intelligence API"
    debug: bool = True

    # LLM key (future use)
    gemini_api_key: str | None = None

    model_config = ConfigDict(
        env_file=".env"
    )


settings = Settings()