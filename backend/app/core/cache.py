from functools import lru_cache

from app.core.config import settings


@lru_cache
def cache_status() -> dict[str, str]:
    return {
        "provider": "redis",
        "url": settings.redis_url,
        "mode": "configured",
    }

