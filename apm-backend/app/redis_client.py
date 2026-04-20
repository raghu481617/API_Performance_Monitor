import redis.asyncio as redis
from app.config import settings
import logging
import asyncio

logger = logging.getLogger(__name__)

redis_pool = None
redis_available = False

async def init_redis():
    global redis_pool, redis_available
    max_retries = 5
    retry_delay = 2 # seconds
    
    for attempt in range(max_retries):
        try:
            redis_pool = redis.ConnectionPool.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
            # Try a simple ping to verify connection
            client = redis.Redis(connection_pool=redis_pool)
            await client.ping()
            redis_available = True
            logger.info("Redis connection pool initialized and verified")
            return
        except Exception as e:
            redis_available = False
            if attempt < max_retries - 1:
                logger.warning(f"Redis connection attempt {attempt + 1} failed, retrying in {retry_delay}s...")
                await asyncio.sleep(retry_delay)
            else:
                logger.error(f"Redis not available after {max_retries} attempts — performance features like rate limiting will be disabled: {e}")

async def get_redis_client():
    if not redis_available:
        return None
    return redis.Redis(connection_pool=redis_pool)

async def close_redis():
    if redis_pool:
        await redis_pool.disconnect()
