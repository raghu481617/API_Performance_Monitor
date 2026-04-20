import logging
from fastapi import APIRouter, Depends, Body
from app.middleware.auth_middleware import check_user_authorization
from app.logic.invite_logic import (
    create_invitation, get_invite_by_token, accept_invitation, 
    list_project_invites, revoke_invitation
)
from app.models.invite_model import InviteCreate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/invites", tags=["Invitations"])

@router.post("/projects/{project_id}", summary="Invite member to project")
async def invite_member(
    project_id: str,
    invite_data: InviteCreate,
    current_user: dict = Depends(check_user_authorization)
):
    return await create_invitation(
        current_user["user_id"], project_id, invite_data.email, invite_data.role
    )

@router.get("/projects/{project_id}", summary="List pending invites")
async def get_project_invites(
    project_id: str,
    current_user: dict = Depends(check_user_authorization)
):
    return await list_project_invites(current_user["user_id"], project_id)

@router.get("/{token}", summary="Get invite details by token")
async def get_invite_details(token: str):
    return await get_invite_by_token(token)

@router.post("/{token}/accept", summary="Accept invitation")
async def accept_invite(
    token: str,
    current_user: dict = Depends(check_user_authorization)
):
    return await accept_invitation(current_user["user_id"], current_user["email"], token)

@router.delete("/{invite_id}", summary="Revoke invitation")
async def delete_invite(
    invite_id: str,
    current_user: dict = Depends(check_user_authorization)
):
    return await revoke_invitation(current_user["user_id"], invite_id)

invite_router = router
