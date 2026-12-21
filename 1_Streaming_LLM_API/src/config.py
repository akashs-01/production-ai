from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Production Streaming LLM API"
    environment: str = "development"

    api_key: str = "secret"

    llm_model: str = "model"

    rate_limit: int = 10

    rate_window_seconds: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

settings = Settings()