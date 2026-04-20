from fastapi import APIRouter, Depends, Query, HTTPException
from typing import List, Optional
from app.helpers.auth_helper import has_admin_access
from app.middleware.auth_middleware import check_user_authorization as get_current_user
from app.logic.audit_logic import get_audit_logs
from app.config import get_collection
from bson import ObjectId

router = APIRouter(prefix="/audit", tags=["Audit"])

@router.get("/projects/{project_id}")
async def fetch_project_audit_logs(
    project_id: str,
    limit: int = Query(50, ge=1, le=100),
    skip: int = Query(0, ge=0),
    current_user: dict = Depends(get_current_user)
):
    """
    Returns the audit logs for a specific project. 
    Requires Admin or Owner access to the project.
    """
    # 1. Check access
    projects_coll = get_collection("APMProjects")
    project = await projects_coll.find_one({"_id": ObjectId(project_id)})
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    if not has_admin_access(str(current_user["user_id"]), project):
        raise HTTPException(status_code=403, detail="Admin access required to view audit logs")
        
    # 2. Fetch logs
    logs = await get_audit_logs(project_id=project_id, limit=limit, skip=skip)
    
    return {
        "logs": logs,
        "project_id": project_id,
        "limit": limit,
        "skip": skip
    }

@router.get("/user")
async def fetch_user_audit_logs(
    limit: int = Query(50, ge=1, le=100),
    skip: int = Query(0, ge=0),
    current_user: dict = Depends(get_current_user)
):
    """
    Returns the audit logs for actions performed by the current user across all projects.
    """
    logs = await get_audit_logs(user_id=str(current_user["user_id"]), limit=limit, skip=skip)
    return logs
