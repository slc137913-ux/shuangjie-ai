"""Application configuration via environment variables."""

from pathlib import Path
from pydantic_settings import BaseSettings


# Project root: 3 levels up from app/config.py → backend/ → shuangjie-ai/
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    # LLM
    llm_api_key: str = ""
    llm_api_base: str = "https://api.deepseek.com"
    llm_model: str = "deepseek-chat"

    # Database
    database_url: str = "sqlite+aiosqlite:///data/sqlite/shuangjie.db"

    # ChromaDB
    chroma_persist_dir: str = "data/chroma"

    # Crawler
    crawl_interval_hours: int = 6

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Embedding
    embedding_model: str = "BAAI/bge-small-zh-v1.5"
    embedding_device: str = "cpu"

    # Matching
    vector_search_top_k: int = 20
    llm_analysis_top_k: int = 10
    relevance_threshold: float = 0.35

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()

# Resolve paths relative to project root
settings.database_url = settings.database_url.replace(
    "sqlite+aiosqlite:///", f"sqlite+aiosqlite:///{PROJECT_ROOT}/"
)

settings.chroma_persist_dir = str(PROJECT_ROOT / settings.chroma_persist_dir)

print(f"Project root: {PROJECT_ROOT}")
print(f"Database: {settings.database_url}")
print(f"ChromaDB: {settings.chroma_persist_dir}")
