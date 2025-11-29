from collections.abc import AsyncGenerator

from redis.asyncio import Redis

from app.config import get_settings
from app.db.session import get_db_session

_settings = get_settings()
_redis: Redis | None = None


def get_settings_dep():
    return _settings


async def get_redis() -> AsyncGenerator[Redis, None]:
    global _redis  # noqa: PLW0603
    if _redis is None:
        _redis = Redis.from_url(_settings.redis_url, decode_responses=False)
    try:
        yield _redis
    finally:
        pass


__all__ = ["get_db_session", "get_settings_dep", "get_redis"]
