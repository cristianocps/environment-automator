"""
Redis cache client and utilities.
"""
import redis
from typing import Optional, Any, Callable
import json
import pickle
from functools import wraps
import hashlib
from app.config import settings

# Redis client instance
redis_client: Optional[redis.Redis] = None


def get_redis_client() -> redis.Redis:
    """
    Get Redis client instance.
    Creates a new client if one doesn't exist.
    """
    global redis_client
    if redis_client is None:
        redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=False  # We'll handle encoding ourselves
        )
    return redis_client


def close_redis_client():
    """Close Redis client connection."""
    global redis_client
    if redis_client is not None:
        redis_client.close()
        redis_client = None


class Cache:
    """Cache utility class for Redis operations."""

    @staticmethod
    def _generate_key(prefix: str, *args, **kwargs) -> str:
        """
        Generate cache key from prefix and arguments.

        Args:
            prefix: Key prefix
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            Cache key string
        """
        # Create a deterministic string from args and kwargs
        key_parts = [prefix]

        for arg in args:
            if arg is not None:
                key_parts.append(str(arg))

        for k, v in sorted(kwargs.items()):
            if v is not None:
                key_parts.append(f"{k}={v}")

        key_string = ":".join(key_parts)

        # Hash long keys to keep them manageable
        if len(key_string) > 200:
            key_hash = hashlib.md5(key_string.encode()).hexdigest()
            return f"{prefix}:{key_hash}"

        return key_string

    @staticmethod
    def get(key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found
        """
        try:
            client = get_redis_client()
            value = client.get(key)
            if value is None:
                return None

            # Try to unpickle the value
            return pickle.loads(value)
        except Exception as e:
            print(f"Cache get error: {e}")
            return None

    @staticmethod
    def set(key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """
        Set value in cache.

        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds (default: settings.CACHE_TTL)

        Returns:
            True if successful, False otherwise
        """
        try:
            client = get_redis_client()
            ttl = ttl or settings.CACHE_TTL

            # Pickle the value for storage
            pickled_value = pickle.dumps(value)
            client.setex(key, ttl, pickled_value)
            return True
        except Exception as e:
            print(f"Cache set error: {e}")
            return False

    @staticmethod
    def delete(key: str) -> bool:
        """
        Delete key from cache.

        Args:
            key: Cache key

        Returns:
            True if successful, False otherwise
        """
        try:
            client = get_redis_client()
            client.delete(key)
            return True
        except Exception as e:
            print(f"Cache delete error: {e}")
            return False

    @staticmethod
    def delete_pattern(pattern: str) -> int:
        """
        Delete all keys matching a pattern.

        Args:
            pattern: Pattern to match (e.g., "software:*")

        Returns:
            Number of keys deleted
        """
        try:
            client = get_redis_client()
            keys = client.keys(pattern)
            if keys:
                return client.delete(*keys)
            return 0
        except Exception as e:
            print(f"Cache delete pattern error: {e}")
            return 0

    @staticmethod
    def clear_all() -> bool:
        """
        Clear all cache entries.
        Use with caution!

        Returns:
            True if successful, False otherwise
        """
        try:
            client = get_redis_client()
            client.flushdb()
            return True
        except Exception as e:
            print(f"Cache clear error: {e}")
            return False

    @staticmethod
    def exists(key: str) -> bool:
        """
        Check if key exists in cache.

        Args:
            key: Cache key

        Returns:
            True if key exists, False otherwise
        """
        try:
            client = get_redis_client()
            return bool(client.exists(key))
        except Exception as e:
            print(f"Cache exists error: {e}")
            return False

    @staticmethod
    def get_ttl(key: str) -> int:
        """
        Get TTL (time to live) for a key.

        Args:
            key: Cache key

        Returns:
            TTL in seconds, -1 if key has no expiry, -2 if key doesn't exist
        """
        try:
            client = get_redis_client()
            return client.ttl(key)
        except Exception as e:
            print(f"Cache get_ttl error: {e}")
            return -2


def cache_response(prefix: str, ttl: Optional[int] = None):
    """
    Decorator to cache function responses.

    Args:
        prefix: Cache key prefix
        ttl: Time to live in seconds (default: settings.CACHE_TTL)

    Usage:
        @cache_response("software:list", ttl=600)
        async def list_software(page: int, category: str):
            # ... expensive operation
            return result
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generate cache key from function arguments
            cache_key = Cache._generate_key(prefix, *args, **kwargs)

            # Try to get from cache
            cached_value = Cache.get(cache_key)
            if cached_value is not None:
                return cached_value

            # Execute function
            result = await func(*args, **kwargs)

            # Store in cache
            Cache.set(cache_key, result, ttl)

            return result

        return wrapper
    return decorator


def invalidate_cache(pattern: str):
    """
    Decorator to invalidate cache after function execution.

    Args:
        pattern: Cache key pattern to invalidate (e.g., "software:*")

    Usage:
        @invalidate_cache("software:*")
        async def create_software(data):
            # ... create software
            return software
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Execute function
            result = await func(*args, **kwargs)

            # Invalidate cache
            Cache.delete_pattern(pattern)

            return result

        return wrapper
    return decorator
