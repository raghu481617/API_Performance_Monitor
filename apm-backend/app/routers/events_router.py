import logging
from typing import Optional
from fastapi import APIRouter, Depends, Query
from datetime import datetime
from app.middleware.auth_middleware import check_user_authorization
from app.logic.events_logic import get_events
from app.models.event_model import PaginatedEventResponse

logger = logging.getLogger(__name__)

class EventsRouter:
    def __init__(self):
        self.router = APIRouter(prefix="/api/v1/projects", tags=["Project Events"])
        self.setup_routes()

    def setup_routes(self):
        self.router.add_api_route(
            "/{project_id}/events",
            self.list_events,
            methods=["GET"],
            response_model=PaginatedEventResponse,
            summary="Fetch project event logs"
        )

    async def list_events(
        self,
        project_id: str,
        page: int = Query(1, ge=1),
        limit: int = Query(50, ge=1, le=100),
        status_code: Optional[int] = Query(None),
        endpoint: Optional[str] = Query(None),
        date_from: Optional[datetime] = Query(None),
        date_to: Optional[datetime] = Query(None),
        current_user: dict = Depends(check_user_authorization)
    ):
        """
        Retrieves paginated event logs for a specific project.
        Supports filtering by status_code, endpoint, and date range.
        """
        logger.info(f"[events_router] GET /events — project_id={project_id}, user={current_user['user_id']}")
        
        result = await get_events(
            user_id=current_user["user_id"],
            project_id=project_id,
            page=page,
            limit=limit,
            status_code=status_code,
            endpoint=endpoint,
            date_from=date_from,
            date_to=date_to
        )
        return result

# Instantiate and export
events_router = EventsRouter().router
