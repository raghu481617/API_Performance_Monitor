import redis.asyncio as redis
from app.config import settings
import logging

logger = logging.getLogger(__name__)

redis_pool = None

async def init_redis():
    global redis_pool
    try:
        redis_pool = redis.ConnectionPool.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
        logger.info("Redis connection pool initialized")
    except Exception as e:
        logger.warning(f"Redis not available — pool init skipped: {e}")

async def get_redis_client():
    return redis.Redis(connection_pool=redis_pool)

async def close_redis():
    if redis_pool:
        await redis_pool.disconnect()
