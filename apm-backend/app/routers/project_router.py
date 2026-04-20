import logging
from typing import Optional, List
from fastapi import APIRouter, Depends, Request, Body
from app.middleware.auth_middleware import check_user_authorization
from app.logic.project_logic import (
    create_project, get_projects, get_project_by_id,
    update_project, delete_project, rotate_api_key,
    add_project_member, list_project_members, remove_project_member, update_member_role
)
from app.models.project_model import ProjectCreate, ProjectUpdate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/projects", tags=["Projects"])

@router.get("/", summary="List user projects")
async def list_projects(current_user: dict = Depends(check_user_authorization)):
    user_id = current_user["user_id"]
    return await get_projects(user_id)

@router.post("/", summary="Create project")
async def create_new_project(
    project_data: ProjectCreate,
    current_user: dict = Depends(check_user_authorization)
):
    user_id = current_user["user_id"]
    return await create_project(user_id, project_data)

@router.get("/{project_id}", summary="Get single project")
async def get_project(
    project_id: str,
    current_user: dict = Depends(check_user_authorization)
):
    user_id = current_user["user_id"]
    return await get_project_by_id(user_id, project_id)

@router.patch("/{project_id}", summary="Update project")
async def update_existing_project(
    project_id: str,
    update_data: ProjectUpdate,
    current_user: dict = Depends(check_user_authorization)
):
    user_id = current_user["user_id"]
    return await update_project(user_id, project_id, update_data.name, update_data.slack_webhook_url)

@router.delete("/{project_id}", summary="Delete project")
async def delete_existing_project(
    project_id: str,
    current_user: dict = Depends(check_user_authorization)
):
    user_id = current_user["user_id"]
    return await delete_project(user_id, project_id)

@router.post("/{project_id}/rotate-key", summary="Rotate API key")
async def rotate_key(
    project_id: str,
    current_user: dict = Depends(check_user_authorization)
):
    user_id = current_user["user_id"]
    return await rotate_api_key(user_id, project_id)

# --- Member Management Endpoints ---

@router.post("/{project_id}/members", summary="Add member to project")
async def add_member(
    project_id: str,
    email: str = Body(..., embed=True),
    role: str = Body("member", embed=True),
    current_user: dict = Depends(check_user_authorization)
):
    admin_id = current_user["user_id"]
    return await add_project_member(admin_id, project_id, email, role)

@router.get("/{project_id}/members", summary="List project members")
async def list_members(
    project_id: str,
    current_user: dict = Depends(check_user_authorization)
):
    user_id = current_user["user_id"]
    return await list_project_members(user_id, project_id)

@router.delete("/{project_id}/members/{user_id}", summary="Remove member from project")
async def remove_member(
    project_id: str,
    user_id: str,
    current_user: dict = Depends(check_user_authorization)
):
    admin_id = current_user["user_id"]
    return await remove_project_member(admin_id, project_id, user_id)

@router.patch("/{project_id}/members/{target_user_id}", summary="Update member role")
async def update_role(
    project_id: str,
    target_user_id: str,
    role: str = Body(..., embed=True),
    current_user: dict = Depends(check_user_authorization)
):
    admin_id = current_user["user_id"]
    return await update_member_role(admin_id, project_id, target_user_id, role)

project_router = router
