from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    app_name: str = Field("Agentic Misinformation Platform", env="APP_NAME")
    app_env: Literal["local", "staging", "prod"] = Field("local", env="APP_ENV")
    api_host: str = Field("0.0.0.0", env="API_HOST")
    api_port: int = Field(8080, env="API_PORT")
    log_level: str = Field("INFO", env="LOG_LEVEL")

    database_url: str = Field(..., env="DATABASE_URL")
    sync_database_url: str = Field(..., env="SYNC_DATABASE_URL")
    redis_url: str = Field(..., env="REDIS_URL")

    chroma_persist_dir: Path = Field(Path("./storage/chroma"), env="CHROMA_PERSIST_DIR")
    embedding_provider: Literal["openai"] = Field("openai", env="EMBEDDING_PROVIDER")
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    openai_model: str = Field("gpt-4o-mini", env="OPENAI_MODEL")
    openai_embedding_model: str = Field("text-embedding-3-large", env="OPENAI_EMBEDDING_MODEL")

    serpapi_key: Optional[str] = Field(None, env="SERPAPI_KEY")
    newsapi_key: Optional[str] = Field(None, env="NEWSAPI_KEY")
    duckduckgo_fallback: bool = Field(True, env="DUCKDUCKGO_FALLBACK")

    google_vision_key: Optional[str] = Field(None, env="GOOGLE_VISION_KEY")

    celery_broker_url: str = Field(..., env="CELERY_BROKER_URL")
    celery_result_backend: str = Field(..., env="CELERY_RESULT_BACKEND")

    default_agent_mode: Literal["off", "conservative", "aggressive"] = Field(
        "conservative", env="DEFAULT_AGENT_MODE"
    )
    followup_confidence_threshold: float = Field(0.7, env="FOLLOWUP_CONFIDENCE_THRESHOLD")
    max_agent_steps: int = Field(4, env="MAX_AGENT_STEPS")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
