from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Runtime configuration. Environment variables use the LC_RAG_ prefix."""

    model_config = SettingsConfigDict(env_prefix="LC_RAG_", env_file=".env", extra="ignore")

    data_dir: Path = Field(default=PROJECT_ROOT / "knowledge_base")
    vector_store_dir: Path = Field(default=PROJECT_ROOT / "data" / "vector_store")
    embedding_model: str = "nomic-embed-text:latest"
    llm_model: str = "llama3.2:latest"
    ollama_base_url: str = "http://127.0.0.1:11434"
    chunk_size: int = Field(default=1000, ge=100, le=5000)
    chunk_overlap: int = Field(default=100, ge=0, le=1000)
    default_top_k: int = Field(default=3, ge=1, le=10)
    max_query_chars: int = Field(default=2000, ge=50, le=10000)
    max_context_chars: int = Field(default=12000, ge=1000, le=50000)
    max_requests_per_minute: int = Field(default=10, ge=1, le=10000)
    api_key: str | None = None
    admin_api_key: str | None = None
    allowed_origins: str = ""

    @property
    def text_dir(self) -> Path:
        return self.data_dir / "text"

    @property
    def pdf_dir(self) -> Path:
        return self.data_dir / "pdfs"

    @property
    def cors_origins(self) -> list[str]:
        return [value.strip() for value in self.allowed_origins.split(",") if value.strip()]
