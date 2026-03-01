"""Caching service using cachetools and diskcache."""

from functools import wraps
from typing import Any, Callable, Optional

from cachetools import TTLCache
from diskcache import Cache

from app.config import get_settings

settings = get_settings()


class CacheService:
    """Hybrid memory + disk cache service."""

    def __init__(self):
        # Memory cache for hot items
        self.memory_cache: TTLCache = TTLCache(
            maxsize=settings.memory_cache_size,
            ttl=settings.cache_ttl,
        )

        # Disk cache for persistence
        settings.cache_dir.mkdir(parents=True, exist_ok=True)
        self.disk_cache = Cache(
            str(settings.cache_dir),
            size_limit=settings.disk_cache_size,
        )

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache (memory first, then disk)."""
        # Try memory cache first
        if key in self.memory_cache:
            return self.memory_cache[key]

        # Try disk cache
        value = self.disk_cache.get(key)
        if value is not None:
            # Promote to memory cache
            self.memory_cache[key] = value
        return value

    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set value in both caches."""
        self.memory_cache[key] = value
        expire = ttl or settings.cache_ttl
        self.disk_cache.set(key, value, expire=expire)

    def delete(self, key: str):
        """Delete value from both caches."""
        self.memory_cache.pop(key, None)
        self.disk_cache.delete(key)

    def clear(self):
        """Clear all caches."""
        self.memory_cache.clear()
        self.disk_cache.clear()


# Global cache instance
_cache: Optional[CacheService] = None


def get_cache() -> CacheService:
    """Get global cache instance."""
    global _cache
    if _cache is None:
        _cache = CacheService()
    return _cache


def cached(key_func: Callable[..., str], ttl: Optional[int] = None):
    """Decorator for caching function results.

    Args:
        key_func: Function to generate cache key from arguments
        ttl: Optional TTL override
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache = get_cache()
            key = key_func(*args, **kwargs)

            value = cache.get(key)
            if value is not None:
                return value

            result = func(*args, **kwargs)
            cache.set(key, result, ttl=ttl)
            return result

        return wrapper

    return decorator
