import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from app.middleware.auth_middleware import check_user_authorization
from app.models.alert_model import AlertCreate, AlertUpdate, AlertResponse
from app.logic.alert_logic import (
    create_alert, get_alerts, update_alert, delete_alert
)

logger = logging.getLogger(__name__)

alert_router = APIRouter(prefix="/api/v1/projects/{project_id}/alerts", tags=["Alerting"])

@alert_router.post("/", response_model=AlertResponse)
async def create_new_alert(
    project_id: str,
    alert_data: AlertCreate,
    current_user: dict = Depends(check_user_authorization)
):
    return await create_alert(current_user["user_id"], project_id, alert_data)

@alert_router.get("/", response_model=List[AlertResponse])
async def list_alerts(
    project_id: str,
    current_user: dict = Depends(check_user_authorization)
):
    return await get_alerts(current_user["user_id"], project_id)

@alert_router.patch("/{alert_id}")
async def update_existing_alert(
    project_id: str,
    alert_id: str,
    update_data: AlertUpdate,
    current_user: dict = Depends(check_user_authorization)
):
    return await update_alert(current_user["user_id"], project_id, alert_id, update_data)

@alert_router.delete("/{alert_id}")
async def delete_existing_alert(
    project_id: str,
    alert_id: str,
    current_user: dict = Depends(check_user_authorization)
):
    return await delete_alert(current_user["user_id"], project_id, alert_id)
