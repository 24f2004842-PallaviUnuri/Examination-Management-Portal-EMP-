
import json
import logging
import redis

logger = logging.getLogger(__name__)

_redis_client = None

def get_redis():
    """
    Returns a Redis client, lazily initialized.
    Uses DB 2 for cache (separate from Celery's DB 0 and DB 1).

    Returns:
        redis.Redis or None: Redis client, or None if unavailable.
    """
    global _redis_client

    if _redis_client is None:
        try:
            _redis_client = redis.Redis(
                host="localhost",
                port=6379,
                db=2,
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2,
            )
            _redis_client.ping()
            logger.info("[cache] Redis cache connection established (DB=2).")
        except Exception as e:
            logger.warning(f"[cache] Redis unavailable: {e}. Caching disabled.")
            _redis_client = None

    return _redis_client

def cache_get(key):
    """
    Retrieve a cached value by key.

    Args:
        key (str): Cache key.

    Returns:
        dict | list | None: Deserialized Python object, or None if not cached.
    """
    try:
        client = get_redis()
        if client is None:
            return None

        raw = client.get(key)
        if raw is None:
            return None

        logger.debug(f"[cache] HIT: '{key}'")
        return json.loads(raw)

    except Exception as e:
        logger.warning(f"[cache] GET failed for '{key}': {e}")
        return None

def cache_set(key, value, ttl=300):
    """
    Store a JSON-serializable value in cache with a TTL.

    Args:
        key (str): Cache key.
        value (dict | list): JSON-serializable value to cache.
        ttl (int): Time-to-live in seconds (default: 300 = 5 minutes).

    Returns:
        bool: True if stored successfully, False otherwise.
    """
    try:
        client = get_redis()
        if client is None:
            return False

        client.setex(key, ttl, json.dumps(value))
        logger.debug(f"[cache] SET: '{key}' (TTL={ttl}s)")
        return True

    except Exception as e:
        logger.warning(f"[cache] SET failed for '{key}': {e}")
        return False

def cache_delete(key):
    """
    Invalidate a specific cache key.

    Args:
        key (str): Cache key to delete.

    Returns:
        bool: True if deleted (or key didn't exist), False on error.
    """
    try:
        client = get_redis()
        if client is None:
            return False

        client.delete(key)
        logger.debug(f"[cache] DELETE: '{key}'")
        return True

    except Exception as e:
        logger.warning(f"[cache] DELETE failed for '{key}': {e}")
        return False

