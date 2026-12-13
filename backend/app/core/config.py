from pathlib import Path

from dotenv import load_dotenv

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")


class Settings(BaseSettings):

    app_name: str = "RepoMind"
    app_env: str = "development"

    llm_model: str = "Qwen/Qwen2.5-0.5B-Instruct"

    embedding_model: str = (
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    repository_dir: Path = (
        PROJECT_ROOT / "data" / "repositories"
    )

    chroma_db_dir: Path = (
        PROJECT_ROOT / "data" / "chroma_db"
    )

    chunk_size: int = 700
    chunk_overlap: int = 100

    top_k: int = 5
    max_new_tokens: int = 256

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()