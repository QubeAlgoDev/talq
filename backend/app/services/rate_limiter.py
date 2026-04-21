"""Redis token-bucket rate limiter per user.

Limits per ARCHITECTURE.md:
  free:    6 takes/min, 10 takes/day
  pro:     6 takes/min, 80 takes/day (soft)
  ent:     6 takes/min, custom per-org
"""

from __future__ import annotations

import time

import redis.asyncio as redis

from app.config import settings
from app.services.pricing import rate_limit_per_min

_redis: redis.Redis | None = None


async def get_redis() -> redis.Redis:
    global _redis
    if _redis is None:
        _redis = redis.from_url(settings.redis_url, decode_responses=True)
    return _redis


async def check_rate_limit(user_id: str, plan: str) -> tuple[bool, int]:
    """Check if the user is rate-limited.

    Returns (allowed, retry_after_seconds).
    Uses a sliding window counter in Redis.
    """
    r = await get_redis()
    limit = rate_limit_per_min(plan)
    window = 60  # seconds

    key = f"ratelimit:{user_id}"
    now = time.time()

    pipe = r.pipeline()
    pipe.zremrangebyscore(key, 0, now - window)
    pipe.zadd(key, {str(now): now})
    pipe.zcard(key)
    pipe.expire(key, window)
    results = await pipe.execute()

    count = results[2]

    if count > limit:
        # Find when the oldest entry will expire
        oldest = await r.zrange(key, 0, 0, withscores=True)
        if oldest:
            retry_after = int(oldest[0][1] + window - now) + 1
            return False, retry_after
        return False, window

    return True, 0
