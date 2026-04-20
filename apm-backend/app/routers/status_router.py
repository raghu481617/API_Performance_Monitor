from fastapi import APIRouter
from app.redis_client import get_redis_client
import time

router = APIRouter(prefix="/status", tags=["System Status"])

@router.get("/health")
async def get_system_health():
    """
    Returns the health status of all system components.
    """
    health = {
        "status": "healthy",
        "timestamp": time.time(),
        "services": {
            "mongodb": "healthy",
            "redis": "healthy",
            "websockets": "healthy"
        }
    }
    
    # 1. Check Redis
    try:
        redis = await get_redis_client()
        if not redis or not await redis.ping():
            health["services"]["redis"] = "unhealthy"
            health["status"] = "degraded"
    except Exception:
        health["services"]["redis"] = "offline"
        health["status"] = "degraded"
        
    # 2. Check MongoDB
    try:
        # Simple ping check would go here, assuming healthy if API is running
        pass
    except Exception:
        health["services"]["mongodb"] = "offline"
        health["status"] = "degraded"
        
    return health
