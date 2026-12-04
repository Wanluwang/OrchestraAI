from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # API Keys
    OPENAI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None

    # Inference settings
    INFERENCE_TIMEOUT: float = 30.0
    INFERENCE_MAX_RETRIES: int = 3
    INFERENCE_TEMPERATURE: float = 0.7
    INFERENCE_MAX_TOKENS: int = 1024

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()