import redis
import json
from typing import Optional
from .config import settings

_r = None

def get_redis():
    global _r
    if _r is None:
        _r = redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _r

async def cache_get(key: str) -> Optional[dict]:
    r = get_redis()
    val = await r.get(key)
    return json.loads(val) if val is not None else None

def cache_set(key: str, value: dict, ttl: int | None = None):
    r = get_redis()
    r.set(key, json.dumps(value, ensure_ascii=False), ex=ttl or settings.CACHE_TTL_SECONDS)
