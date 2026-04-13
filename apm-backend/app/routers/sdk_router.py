import logging
from typing import List
from fastapi import APIRouter, Depends, status, Body
from app.middleware.sdk_middleware import check_sdk_authorization
from app.logic.sdk_logic import validate_sdk_request, ingest_event, ingest_batch
from app.models.event_model import EventCreate

logger = logging.getLogger(__name__)

class SDKRouter:
    def __init__(self):
        self.router = APIRouter(prefix="/api/v1/sdk", tags=["SDK"])
        self.setup_routes()

    def setup_routes(self):
        # Existing health check
        self.router.add_api_route(
            "/health", 
            self.sdk_health, 
            methods=["GET"], 
            summary="Validate SDK connection"
        )
        
        # Single event ingestion
        self.router.add_api_route(
            "/events",
            self.post_event,
            methods=["POST"],
            status_code=status.HTTP_202_ACCEPTED,
            summary="Ingest single SDK event"
        )
        
        # Batch event ingestion
        self.router.add_api_route(
            "/events/batch",
            self.post_batch_events,
            methods=["POST"],
            status_code=status.HTTP_202_ACCEPTED,
            summary="Ingest batch of SDK events (max 100)"
        )

    async def sdk_health(self, project_info: dict = Depends(check_sdk_authorization)):
        logger.info(f"[sdk_router] GET /health — project_id={project_info['project_id']}")
        return await validate_sdk_request(project_info)

    async def post_event(
        self,
        event: EventCreate,
        project_info: dict = Depends(check_sdk_authorization)
    ):
        """
        Receives a single event and pushes it to the ingestion queue.
        Returns 202 Accepted immediately.
        """
        logger.info(f"[sdk_router] POST /events — project_id={project_info['project_id']}")
        return await ingest_event(project_info["project_id"], event.dict())

    async def post_batch_events(
        self,
        events: List[EventCreate] = Body(..., max_items=100),
        project_info: dict = Depends(check_sdk_authorization)
    ):
        """
        Receives a batch of events and pushes them to the ingestion queue.
        """
        logger.info(f"[sdk_router] POST /events/batch — count={len(events)}")
        return await ingest_batch(project_info["project_id"], events)

# Instantiate and export
sdk_router = SDKRouter().router
