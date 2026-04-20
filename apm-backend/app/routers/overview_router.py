import logging
import json
from fastapi import APIRouter, Depends
from app.middleware.auth_middleware import check_user_authorization
from app.logic.overview_logic import get_system_overview
from app.redis_client import get_redis_client
from app.config import get_collection

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/overview", tags=["Overview"])

@router.get("/", summary="Get fleet-wide system overview")
async def get_fleet_overview(current_user: dict = Depends(check_user_authorization)):
    """
    Returns aggregated metrics across all projects for the current user.
    Optimized with Redis Caching.
    """
    user_id = str(current_user["user_id"])
    cache_key = f"cache:fleet_overview:{user_id}"
    
    # 1. Try Cache
    try:
        redis = await get_redis_client()
        if redis:
            cached_data = await redis.get(cache_key)
            if cached_data:
                return json.loads(cached_data)
    except Exception as e:
        logger.error(f"Redis cache error: {e}")
        
    # 2. Compute from DB
    response_data = await get_system_overview(user_id)
    
    # 3. Save to Cache
    try:
        redis = await get_redis_client()
        if redis:
            await redis.setex(cache_key, 60, json.dumps(response_data))
    except Exception as e:
        logger.error(f"Redis set error: {e}")
        
    return response_data

overview_router = router
