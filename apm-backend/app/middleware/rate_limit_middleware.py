import time
import logging
from fastapi import Request, HTTPException, status
from app.redis_client import get_redis_client

logger = logging.getLogger(__name__)

async def rate_limit_middleware(request: Request, call_next):
    """
    Middleware to enforce rate limits on sensitive endpoints.
    Uses Redis sliding window.
    """
    path = request.url.path
    
    # 1. Define sensitive paths and their limits
    # (endpoint_prefix, limit_per_minute, identifier_source)
    limits = [
        ("/api/v1/sdk", 1000, "header:x-api-key"),
        ("/api/v1/auth/login", 10, "ip"),
        ("/api/v1/auth/register", 5, "ip")
    ]
    
    active_limit = None
    for prefix, limit, source in limits:
        if path.startswith(prefix):
            active_limit = (limit, source)
            break
            
    if not active_limit:
        return await call_next(request)
        
    limit, source = active_limit
    
    # 2. Get Identifier
    identifier = None
    if source == "ip":
        # Check X-Forwarded-For for proxy support
        x_forwarded_for = request.headers.get("X-Forwarded-For")
        if x_forwarded_for:
            identifier = x_forwarded_for.split(",")[0].strip()
        else:
            identifier = request.client.host
    elif source.startswith("header:"):
        header_name = source.split(":")[1]
        identifier = request.headers.get(header_name)
        
    if not identifier:
        # If no identifier for a required check, we let it pass to the router 
        # where it will likely fail auth anyway.
        return await call_next(request)
        
    # 3. Check Redis
    try:
        redis = await get_redis_client()
        if not redis:
            return await call_next(request) # Fallback: let it pass if Redis is down
            
        now = time.time()
        key = f"ratelimit:{path}:{identifier}"
        
        # Sliding window using Redis Sorted Set
        async with redis.pipeline(transaction=True) as pipe:
            pipe.zremrangebyscore(key, 0, now - 60) # Remove requests older than 60s
            pipe.zadd(key, {str(now): now})
            pipe.zcard(key) # Get count of requests in last 60s
            pipe.expire(key, 61)
            results = await pipe.execute()
            
        request_count = results[2]
        
        if request_count > limit:
            logger.warning(f"[ratelimit] Limit exceeded for {identifier} on {path}")
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please try again in a minute."
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[ratelimit] Error: {e}")
        # On Redis error, we fail open (allow request) to ensure availability
        
    return await call_next(request)
