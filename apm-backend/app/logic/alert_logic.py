import logging
from datetime import datetime
from typing import List, Optional
from bson import ObjectId
from fastapi import HTTPException
from app.config import get_collection
from app.models.alert_model import AlertCreate, AlertDocument, AlertUpdate
from app.helpers.auth_helper import has_project_access, has_admin_access

logger = logging.getLogger(__name__)

async def validate_project_access(user_id: str, project_id: str, require_admin: bool = False):
    coll = get_collection("APMProjects")
    project = await coll.find_one({"_id": ObjectId(project_id)})
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if require_admin:
        if not has_admin_access(user_id, project):
            raise HTTPException(status_code=403, detail="Admin access required")
    else:
        if not has_project_access(user_id, project):
            raise HTTPException(status_code=403, detail="Access denied")
    
    return project

async def create_alert(user_id: str, project_id: str, alert_data: AlertCreate):
    # Only admins/owners can create alerts
    await validate_project_access(user_id, project_id, require_admin=True)
    
    coll = get_collection("APMAlerts")
    alert_doc = AlertDocument(
        project_id=project_id,
        **alert_data.dict()
    )
    
    result = await coll.insert_one(alert_doc.dict())
    alert_doc_dict = alert_doc.dict()
    alert_doc_dict["id"] = str(result.inserted_id)
    return alert_doc_dict

async def get_alerts(user_id: str, project_id: str):
    # Any member can view alerts
    await validate_project_access(user_id, project_id, require_admin=False)
    coll = get_collection("APMAlerts")
    cursor = coll.find({"project_id": project_id})
    alerts = []
    async for doc in cursor:
        doc["id"] = str(doc["_id"])
        alerts.append(doc)
    return alerts

async def update_alert(user_id: str, project_id: str, alert_id: str, update_data: AlertUpdate):
    # Only admins can update
    await validate_project_access(user_id, project_id, require_admin=True)
    coll = get_collection("APMAlerts")
    
    update_dict = {k: v for k, v in update_data.dict().items() if v is not None}
    if not update_dict:
        raise HTTPException(status_code=400, detail="No update data provided")
        
    result = await coll.update_one(
        {"_id": ObjectId(alert_id), "project_id": project_id},
        {"$set": update_dict}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Alert not found")
        
    return {"status": "success", "updated_fields": list(update_dict.keys())}

async def delete_alert(user_id: str, project_id: str, alert_id: str):
    # Only admins can delete
    await validate_project_access(user_id, project_id, require_admin=True)
    coll = get_collection("APMAlerts")
    result = await coll.delete_one({"_id": ObjectId(alert_id), "project_id": project_id})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Alert not found")
        
    return {"status": "success", "message": "Alert deleted"}

async def ensure_alert_indexes():
    coll = get_collection("APMAlerts")
    await coll.create_index("project_id")
    logger.info("Alert indexes ensured")
