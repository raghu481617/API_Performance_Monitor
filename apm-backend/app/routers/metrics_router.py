import logging
from typing import List, Literal, Optional
from fastapi import APIRouter, Depends, Query
from app.middleware.auth_middleware import check_user_authorization
from app.logic.metrics_logic import (
    get_metrics, get_timeseries, get_endpoints, get_status_code_distribution
)
from app.models.metrics_model import (
    MetricsResponse, TimeSeriesPoint, EndpointStats
)

logger = logging.getLogger(__name__)

class MetricsRouter:
    def __init__(self):
        self.router = APIRouter(prefix="/api/v1/projects/{project_id}", tags=["Metrics"])
        self.setup_routes()

    def setup_routes(self):
        self.router.add_api_route("/metrics", self.metrics, methods=["GET"], response_model=MetricsResponse)
        self.router.add_api_route("/timeseries", self.timeseries, methods=["GET"], response_model=List[TimeSeriesPoint])
        self.router.add_api_route("/endpoints", self.endpoints, methods=["GET"], response_model=List[EndpointStats])
        self.router.add_api_route("/status-codes", self.status_codes, methods=["GET"])

    async def metrics(
        self,
        project_id: str,
        range: Literal["1h", "6h", "24h", "7d"] = Query("24h"),
        current_user: dict = Depends(check_user_authorization)
    ):
        logger.info(f"[metrics_router] GET /metrics — project={project_id}")
        return await get_metrics(current_user["user_id"], project_id, range)

    async def timeseries(
        self,
        project_id: str,
        range: Literal["1h", "6h", "24h", "7d"] = Query("24h"),
        interval: Literal["1min", "5min", "1h"] = Query("1h"),
        current_user: dict = Depends(check_user_authorization)
    ):
        logger.info(f"[metrics_router] GET /timeseries — project={project_id}")
        return await get_timeseries(current_user["user_id"], project_id, range, interval)

    async def endpoints(
        self,
        project_id: str,
        range: Literal["1h", "6h", "24h", "7d"] = Query("24h"),
        limit: int = Query(20, ge=1, le=100),
        current_user: dict = Depends(check_user_authorization)
    ):
        logger.info(f"[metrics_router] GET /endpoints — project={project_id}")
        return await get_endpoints(current_user["user_id"], project_id, range, limit)

    async def status_codes(
        self,
        project_id: str,
        range: Literal["1h", "6h", "24h", "7d"] = Query("24h"),
        current_user: dict = Depends(check_user_authorization)
    ):
        logger.info(f"[metrics_router] GET /status-codes — project={project_id}")
        return await get_status_code_distribution(current_user["user_id"], project_id, range)

# Instantiate and export
metrics_router = MetricsRouter().router
