from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    # Google AI
    google_api_key: SecretStr
    google_model: str = "gemini-3.6-flash"
    google_embedding_model: str = "gemini-embedding-001"

    # Pinecone
    pinecone_api_key: SecretStr
    pinecone_index_name: str = "devdocs-ai"

    # Storage
    upload_dir: Path = BASE_DIR / "data" / "uploads"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # DB
    database_url: str = f"sqlite:///{BASE_DIR / 'data' / 'devdocs.db'}"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
