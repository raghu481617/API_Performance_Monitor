import time
import logging
from fastapi import HTTPException
from app.redis_client import get_redis_client

logger = logging.getLogger(__name__)

async def check_rate_limit(project_id: str, limit: int = 10000) -> bool:
    """
    Sliding window rate limiter using Redis sorted sets.
    """
    redis = await get_redis_client()
    if not redis:
        return True # Fail safe if Redis is down
        
    key = f"ratelimit:{project_id}"
    now = time.time()
    window_start = now - 60  # 60 seconds window

    try:
        # Pipeline for atomic operations
        async with redis.pipeline(transaction=True) as pipe:
            # Remove old timestamps outside the window
            pipe.zremrangebyscore(key, 0, window_start)
            # Add current timestamp
            pipe.zadd(key, {str(now): now})
            # Count elements in the window
            pipe.zcard(key)
            # Set TTL
            pipe.expire(key, 60)
            
            # Execute pipeline
            _, _, count, _ = await pipe.execute()

        if count > limit:
            logger.warning(f"[rate_limiter] Rate limit exceeded for project {project_id}: {count}/{limit}")
            return False
        
        return True
    
    except Exception as e:
        logger.error(f"[rate_limiter] Error checking rate limit: {e}")
        # In case of Redis error, we fail safe (allow request) or fail hard? 
        # Requirement says raise 429 if count > limit, so we allow if Redis is down for now.
        return True
