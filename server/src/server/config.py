from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

from pydantic import HttpUrl, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    # Provider Selection
    model_provider: Literal["ollama", "google"] = "ollama"

    # Ollama Configuration
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3.6:35b-a3b"
    ollama_embedding_model: str = "qwen3-embedding:0.6b"
    embedding_dimensions: int = 768

    # Google Configuration
    google_api_key: Optional[SecretStr] = None
    google_model: str = "gemini-3.6-flash"
    google_embedding_model: str = "gemini-embedding-001"

    # Pinecone Configuration
    pinecone_api_key: SecretStr
    pinecone_index_name: str = "devdocs-ai-vectors"
    pinecone_eval_namespace: str = "devdocs-evaluation"

    # Storage
    upload_dir: Path = Path("./data/uploads")

    # LangSmith / LangChain Tracing
    langsmith_api_key: Optional[SecretStr] = None
    langsmith_tracing: bool = True
    langsmith_project: str = "devdocs"
    langsmith_endpoint: HttpUrl = "https://api.smith.langchain.com"

    # db url
    database_url: str = "sqlite:///./devdocs.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_provider_keys(self) -> "Settings":
        """Ensure required API keys exist based on the active provider and tracing settings."""
        if self.model_provider == "google" and not self.google_api_key:
            raise ValueError("GOOGLE_API_KEY is required when MODEL_PROVIDER='google'")

        if self.langsmith_tracing and not self.langsmith_api_key:
            raise ValueError(
                "LANGSMITH_API_KEY is required when LANGSMITH_TRACING=true"
            )

        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
