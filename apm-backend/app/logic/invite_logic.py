import logging
import secrets
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from bson import ObjectId
from app.config import get_collection
from app.models.invite_model import InviteDocument, InviteResponse
from app.helpers.auth_helper import has_admin_access

logger = logging.getLogger(__name__)

COLLECTION_NAME = "APMInvitations"
PROJECT_COLLECTION = "APMProjects"
USER_COLLECTION = "APMUsers"

async def create_invitation(user_id: str, project_id: str, email: str, role: str):
    logger.info(f"[create_invitation] project={project_id}, email={email}")
    
    # 1. Verify project & admin access
    proj_coll = get_collection(PROJECT_COLLECTION)
    project = await proj_coll.find_one({"_id": ObjectId(project_id)})
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if not has_admin_access(user_id, project):
        raise HTTPException(status_code=403, detail="Admin access required to invite members")

    # 2. Check if user is already a member
    if project.get("owner_id") == email or any(m.get("email") == email for m in project.get("members", [])):
         # Note: owner_id is ID, but we check email if we had it. 
         # Let's check by user_id if they exist
         user_coll = get_collection(USER_COLLECTION)
         existing_user = await user_coll.find_one({"email": email})
         if existing_user:
             uid = str(existing_user["_id"])
             if project["owner_id"] == uid or any(m["user_id"] == uid for m in project.get("members", [])):
                 raise HTTPException(status_code=400, detail="User is already a member")

    # 3. Check for existing pending invite
    inv_coll = get_collection(COLLECTION_NAME)
    existing_invite = await inv_coll.find_one({"project_id": project_id, "email": email, "status": "pending"})
    if existing_invite:
        if existing_invite["expires_at"].replace(tzinfo=timezone.utc) > datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="A pending invitation already exists for this email")

    # 4. Create Invitation
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    
    invite = InviteDocument(
        email=email,
        project_id=project_id,
        project_name=project.get("name", "Unknown Project"),
        invited_by=user_id,
        role=role,
        token=token,
        created_at=datetime.now(timezone.utc),
        expires_at=expires_at
    )
    
    await inv_coll.insert_one(invite.model_dump())
    
    # In a real SaaS, you'd send an email here.
    logger.info(f"[create_invitation] Invite created. Token: {token}")
    
    return {"message": "Invitation sent successfully", "token": token}

async def get_invite_by_token(token: str):
    inv_coll = get_collection(COLLECTION_NAME)
    invite = await inv_coll.find_one({"token": token, "status": "pending"})
    
    if not invite:
        raise HTTPException(status_code=404, detail="Invitation not found or already accepted")
    
    if invite["expires_at"].replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        await inv_coll.update_one({"_id": invite["_id"]}, {"$set": {"status": "expired"}})
        raise HTTPException(status_code=400, detail="Invitation has expired")
    
    return {
        "id": str(invite["_id"]),
        "email": invite["email"],
        "project_name": invite["project_name"],
        "role": invite["role"]
    }

async def accept_invitation(user_id: str, email: str, token: str):
    inv_coll = get_collection(COLLECTION_NAME)
    invite = await inv_coll.find_one({"token": token, "status": "pending"})
    
    if not invite:
        raise HTTPException(status_code=404, detail="Invitation not found")
    
    if invite["email"] != email:
        raise HTTPException(status_code=403, detail="This invitation was sent to a different email address")

    if invite["expires_at"].replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invitation has expired")

    # 1. Add to project
    proj_coll = get_collection(PROJECT_COLLECTION)
    project_id = invite["project_id"]
    
    # Check if already a member (safety)
    project = await proj_coll.find_one({"_id": ObjectId(project_id)})
    if any(m["user_id"] == user_id for m in project.get("members", [])):
        await inv_coll.update_one({"_id": invite["_id"]}, {"$set": {"status": "accepted"}})
        return {"message": "You are already a member of this project"}

    new_member = {
        "user_id": user_id,
        "email": email,
        "role": invite["role"]
    }
    
    await proj_coll.update_one(
        {"_id": ObjectId(project_id)},
        {"$push": {"members": new_member}}
    )
    
    # 2. Mark invite as accepted
    await inv_coll.update_one({"_id": invite["_id"]}, {"$set": {"status": "accepted"}})
    
    logger.info(f"[accept_invitation] User {user_id} joined project {project_id}")
    return {"message": "Invitation accepted successfully", "project_id": project_id}

async def list_project_invites(user_id: str, project_id: str):
    proj_coll = get_collection(PROJECT_COLLECTION)
    project = await proj_coll.find_one({"_id": ObjectId(project_id)})
    if not project or not has_admin_access(user_id, project):
        raise HTTPException(status_code=403, detail="Access denied")

    inv_coll = get_collection(COLLECTION_NAME)
    cursor = inv_coll.find({"project_id": project_id, "status": "pending"})
    
    invites = []
    async for doc in cursor:
        invites.append({
            "id": str(doc["_id"]),
            "email": doc["email"],
            "role": doc["role"],
            "created_at": doc["created_at"],
            "token": doc["token"] # Usually don't expose tokens in list, but helpful for dev
        })
    return invites

async def revoke_invitation(user_id: str, invite_id: str):
    inv_coll = get_collection(COLLECTION_NAME)
    invite = await inv_coll.find_one({"_id": ObjectId(invite_id)})
    if not invite:
        raise HTTPException(status_code=404, detail="Invitation not found")
    
    proj_coll = get_collection(PROJECT_COLLECTION)
    project = await proj_coll.find_one({"_id": ObjectId(invite["project_id"])})
    if not project or not has_admin_access(user_id, project):
        raise HTTPException(status_code=403, detail="Access denied")
    
    await inv_coll.delete_one({"_id": ObjectId(invite_id)})
    return {"message": "Invitation revoked"}

async def ensure_invite_indexes():
    coll = get_collection(COLLECTION_NAME)
    await coll.create_index("token", unique=True)
    await coll.create_index("expires_at", expireAfterSeconds=0)
    logger.info("Invitation indexes ensured")
