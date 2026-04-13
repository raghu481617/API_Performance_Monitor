from fastapi import APIRouter
from app import database
from app.redis_client import get_redis_client
import logging

logger = logging.getLogger(__name__)

class HealthRouter:
    def __init__(self):
        self.router = APIRouter()
        self.setup_routes()

    def setup_routes(self):
        self.router.add_api_route("/health", self.health_check, methods=["GET"])

    async def health_check(self):
        health_status = {
            "status": "ok",
            "service": "apm-backend",
            "dependencies": {
                "mongodb": "down",
                "redis": "down"
            }
        }

        # Check MongoDB
        try:
            # Motor connectivity check
            if database.db is not None:
                await database.db.command("ping")
                health_status["dependencies"]["mongodb"] = "up"
        except Exception as e:
            logger.error(f"MongoDB health check failed: {e}")

        # Check Redis
        try:
            redis_client = await get_redis_client()
            if await redis_client.ping():
                health_status["dependencies"]["redis"] = "up"
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")

        # Overall status check
        if health_status["dependencies"]["mongodb"] == "down" or health_status["dependencies"]["redis"] == "down":
            health_status["status"] = "warning"

        return health_status

# Instantiate and export the router instance
health_router = HealthRouter().router
