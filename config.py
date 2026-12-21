from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = (
        "Production AI API"
    )

    environment: str = (
        "development"
    )

    llm_api_key: str

    llm_model: str = (
        "model"
    )

    model_config = SettingsConfigDict(
        env_file=".env"
    )

settings=Settings()