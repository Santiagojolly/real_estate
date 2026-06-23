import json
import os
import hashlib
from typing import Any, Optional, Callable
from functools import wraps
import redis

# Use an in-memory dictionary if Redis is not available locally
_MOCK_REDIS = {}

class RedisService:
    def __init__(self):
        self.redis_url = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
        self.client = None
        self.is_connected = False
        self.hits = 0
        self.misses = 0
        try:
            self.client = redis.Redis.from_url(self.redis_url, decode_responses=True)
            # Ping to check connection
            self.client.ping()
            self.is_connected = True
            print("[REDIS] Connected successfully to Redis.")
        except Exception as e:
            print(f"[REDIS] Failed to connect to Redis, falling back to in-memory cache: {e}")
            self.is_connected = False

    def get(self, key: str) -> Optional[Any]:
        try:
            if self.is_connected:
                val = self.client.get(key)
                if val:
                    self.hits += 1
                    print(f"[REDIS HIT] Key: {key}")
                    return json.loads(val)
            else:
                if key in _MOCK_REDIS:
                    self.hits += 1
                    print(f"[REDIS HIT] (mock) Key: {key}")
                    return json.loads(_MOCK_REDIS[key])
        except Exception as e:
            print(f"[REDIS ERROR] Failed to get key {key}: {e}")
        self.misses += 1
        print(f"[REDIS MISS] Key: {key}")
        return None

    def set(self, key: str, value: Any, ttl_seconds: int = 3600):
        try:
            val_str = json.dumps(value)
            if self.is_connected:
                self.client.setex(key, ttl_seconds, val_str)
            else:
                _MOCK_REDIS[key] = val_str
            print(f"[CACHE SAVED] Key: {key} (TTL: {ttl_seconds}s)")
        except Exception as e:
            print(f"[REDIS ERROR] Failed to set key {key}: {e}")

    def delete(self, key: str):
        try:
            if self.is_connected:
                self.client.delete(key)
            else:
                if key in _MOCK_REDIS:
                    del _MOCK_REDIS[key]
        except Exception as e:
            print(f"[REDIS ERROR] Failed to delete key {key}: {e}")


redis_service = RedisService()

def cache_with_ttl(prefix: str, ttl: int = 3600):
    """
    Decorator to cache function results in Redis.
    The cache key is formed using the prefix and the hashed arguments.
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create a deterministic hash of the arguments
            arg_str = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True, default=str)
            arg_hash = hashlib.md5(arg_str.encode()).hexdigest()
            cache_key = f"{prefix}:{arg_hash}"
            
            cached_result = redis_service.get(cache_key)
            if cached_result is not None:
                return cached_result
                
            result = func(*args, **kwargs)
            if result is not None:
                redis_service.set(cache_key, result, ttl_seconds=ttl)
            return result
        return wrapper
    return decorator

def generate_cache_key(prefix: str, *args) -> str:
    """Helper to generate consistent keys for manual caching."""
    key_str = "_".join(str(a) for a in args).lower().replace(" ", "_")
    return f"{prefix}:{key_str}"
