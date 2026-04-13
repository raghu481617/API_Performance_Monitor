import logging
from typing import Optional
from fastapi import APIRouter, Depends, Form
from app.middleware.auth_middleware import check_user_authorization
from app.logic.project_logic import (
    create_project, get_projects, get_project_by_id,
    update_project, delete_project, rotate_api_key
)
from app.models.project_model import ProjectCreate

logger = logging.getLogger(__name__)

class ProjectRouter:
    def __init__(self):
        self.router = APIRouter(prefix="/api/v1/projects", tags=["Projects"])
        self.setup_routes()

    def setup_routes(self):
        self.router.add_api_route("/", self.list_projects, methods=["GET"], summary="List user projects")
        self.router.add_api_route("/", self.create_new_project, methods=["POST"], summary="Create project")
        self.router.add_api_route("/{project_id}", self.get_project, methods=["GET"], summary="Get single project")
        self.router.add_api_route("/{project_id}", self.update_existing_project, methods=["PATCH"], summary="Update project")
        self.router.add_api_route("/{project_id}", self.delete_existing_project, methods=["DELETE"], summary="Delete project")
        self.router.add_api_route("/{project_id}/rotate-key", self.rotate_key, methods=["POST"], summary="Rotate API key")

    async def list_projects(self, current_user: dict = Depends(check_user_authorization)):
        return await get_projects(current_user["user_id"])

    async def create_new_project(
        self,
        name: str = Form(...),
        slack_webhook_url: Optional[str] = Form(None),
        current_user: dict = Depends(check_user_authorization)
    ):
        project_data = ProjectCreate(name=name, slack_webhook_url=slack_webhook_url)
        return await create_project(current_user["user_id"], project_data)

    async def get_project(self, project_id: str, current_user: dict = Depends(check_user_authorization)):
        return await get_project_by_id(current_user["user_id"], project_id)

    async def update_existing_project(
        self,
        project_id: str,
        name: Optional[str] = Form(None),
        slack_webhook_url: Optional[str] = Form(None),
        current_user: dict = Depends(check_user_authorization)
    ):
        return await update_project(current_user["user_id"], project_id, name, slack_webhook_url)

    async def delete_existing_project(self, project_id: str, current_user: dict = Depends(check_user_authorization)):
        return await delete_project(current_user["user_id"], project_id)

    async def rotate_key(self, project_id: str, current_user: dict = Depends(check_user_authorization)):
        return await rotate_api_key(current_user["user_id"], project_id)

project_router = ProjectRouter().router
