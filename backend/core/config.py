"""
Core configuration — loads from .env / environment variables.
Uses pydantic-settings for type validation.
"""
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── LLM Config ──────────────────────────────────────────────────────────
    GOOGLE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    OPENROUTER_API_KEY: str = ""
    LLM_PROVIDER: str = "gemini"           # gemini | openai | openrouter
    LLM_MODEL: str = "gemini-2.0-flash"

    # ── ChromaDB ────────────────────────────────────────────────────────────
    CHROMA_DB_PATH: Path = Path("./data/chromadb")
    CHROMA_COLLECTION_NAME: str = "intelli_credit_docs"

    # ── App ─────────────────────────────────────────────────────────────────
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    # ── Data Directories ────────────────────────────────────────────────────
    UPLOAD_DIR: Path = Path("./data/uploads")
    CAM_OUTPUT_DIR: Path = Path("./data/cam_outputs")


settings = Settings()
