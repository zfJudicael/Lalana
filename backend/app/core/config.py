from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[1]
ENV_FILE = BASE_DIR / ".env"

class Settings(BaseSettings):
    APP_NAME: str = "Lalana"
    APP_ENV: str = "development"

    LLM_PROVIDER: str = "ollama"
    LLM_MODEL: str = "llama3.1"
    LLM_TEMPERATURE: float = 0.2
    LLM_BASE_URL: str | None = None
    LLM_API_KEY: str | None = None

    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    # DATABASE_URL: str

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()