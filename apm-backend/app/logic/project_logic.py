import logging
from datetime import datetime, timezone
from fastapi import HTTPException
from bson import ObjectId
from typing import List, Optional

from app.config import get_collection
from app.models.project_model import ProjectCreate, ProjectDocument, ProjectResponse, ProjectMember
from app.helpers.project_helper import generate_api_key, hash_api_key, get_fast_hash
from app.helpers.auth_helper import get_user_role_in_project, has_project_access, has_admin_access
from app.logic.audit_logic import log_action

logger = logging.getLogger(__name__)

COLLECTION_NAME = "APMProjects"

async def create_project(user_id: str, project_data: ProjectCreate) -> dict:
    logger.info(f"[create_project] START — user={user_id}, name={project_data.name}")
    api_key = generate_api_key()
    api_key_hash = hash_api_key(api_key)
    api_key_v2_hash = get_fast_hash(api_key)

    doc = ProjectDocument(
        name=project_data.name,
        owner_id=user_id,
        members=[], # Starts with no members
        api_key_hash=api_key_hash,
        api_key_v2_hash=api_key_v2_hash,
        slack_webhook_url=project_data.slack_webhook_url,
        created_at=datetime.now(timezone.utc)
    )

    collection = get_collection(COLLECTION_NAME)
    result = await collection.insert_one(doc.model_dump())
    logger.info(f"[create_project] Project created — id={result.inserted_id}")

    return {
        "id": str(result.inserted_id),
        "name": doc.name,
        "api_key": api_key
    }

async def get_projects(user_id: str) -> List[ProjectResponse]:
    logger.info(f"[get_projects] START — user={user_id}")
    collection = get_collection(COLLECTION_NAME)
    
    # Find projects where user is owner OR user is in members list
    cursor = collection.find({
        "$or": [
            {"owner_id": user_id},
            {"members.user_id": user_id}
        ]
    })
    
    projects = []
    async for doc in cursor:
        role = get_user_role_in_project(user_id, doc)
        projects.append(ProjectResponse(
            id=str(doc["_id"]),
            name=doc.get("name", ""),
            owner_id=doc.get("owner_id"),
            role=role,
            created_at=doc.get("created_at"),
            slack_webhook_url=doc.get("slack_webhook_url"),
            members_count=len(doc.get("members", []))
        ))
    return projects

async def get_project_by_id(user_id: str, project_id: str) -> ProjectResponse:
    if not project_id or not ObjectId.is_valid(project_id):
        raise HTTPException(status_code=400, detail="Invalid project ID format")
        
    collection = get_collection(COLLECTION_NAME)
    doc = await collection.find_one({"_id": ObjectId(project_id)})
    
    if not doc:
        raise HTTPException(status_code=404, detail="Project not found")
    
    role = get_user_role_in_project(user_id, doc)
    if not role:
        raise HTTPException(status_code=403, detail="Access denied")

    return ProjectResponse(
        id=str(doc["_id"]),
        name=doc.get("name", ""),
        owner_id=doc.get("owner_id"),
        role=role,
        created_at=doc.get("created_at"),
        slack_webhook_url=doc.get("slack_webhook_url"),
        members_count=len(doc.get("members", []))
    )

async def update_project(user_id: str, project_id: str, name: str, slack_webhook_url: str = None) -> ProjectResponse:
    if not project_id or not ObjectId.is_valid(project_id):
        raise HTTPException(status_code=400, detail="Invalid project ID format")
        
    collection = get_collection(COLLECTION_NAME)
    doc = await collection.find_one({"_id": ObjectId(project_id)})
    
    if not doc:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if not has_admin_access(user_id, doc):
        raise HTTPException(status_code=403, detail="Admin access required")

    update_data = {}
    if name is not None:
        update_data["name"] = name
    if slack_webhook_url is not None:
        update_data["slack_webhook_url"] = slack_webhook_url

    if not update_data:
        raise HTTPException(status_code=400, detail="No valid fields to update")

    result = await collection.find_one_and_update(
        {"_id": ObjectId(project_id)},
        {"$set": update_data},
        return_document=True
    )

    return ProjectResponse(
        id=str(result["_id"]),
        name=result.get("name", ""),
        owner_id=result.get("owner_id"),
        role=get_user_role_in_project(user_id, result),
        created_at=result.get("created_at"),
        slack_webhook_url=result.get("slack_webhook_url"),
        members_count=len(result.get("members", []))
    )

async def delete_project(user_id: str, project_id: str) -> dict:
    if not project_id or not ObjectId.is_valid(project_id):
        raise HTTPException(status_code=400, detail="Invalid project ID format")
        
    collection = get_collection(COLLECTION_NAME)
    doc = await collection.find_one({"_id": ObjectId(project_id)})
    
    if not doc:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if doc.get("owner_id") != user_id:
        raise HTTPException(status_code=403, detail="Only the owner can delete the project")
    
    # Purge project
    await collection.delete_one({"_id": ObjectId(project_id)})
    
    # Cascade Delete: Purge events
    events_coll = get_collection("APMEvents")
    await events_coll.delete_many({"project_id": project_id})
    
    # Cascade Delete: Purge alerts
    alerts_coll = get_collection("APMAlerts")
    await alerts_coll.delete_many({"project_id": project_id})

    # Audit Log
    await log_action(user_id, "PROJECT_DELETED", project_id)

    # Cleanup Redis stats
    try:
        from app.redis_client import get_redis_client
        redis = await get_redis_client()
        await redis.delete(f"stats:{project_id}:today")
    except Exception as e:
        logger.warning(f"Redis cleanup failed: {e}")
    
    logger.info(f"[delete_project] Project and all associated data purged — id={project_id}")
    return {"message": "Project and all associated data deleted successfully"}

async def rotate_api_key(user_id: str, project_id: str) -> dict:
    collection = get_collection(COLLECTION_NAME)
    doc = await collection.find_one({"_id": ObjectId(project_id)})
    
    if not doc:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if not has_admin_access(user_id, doc):
        raise HTTPException(status_code=403, detail="Admin access required")

    new_api_key = generate_api_key()
    new_api_key_hash = hash_api_key(new_api_key)
    new_api_key_v2_hash = get_fast_hash(new_api_key)

    await collection.update_one(
        {"_id": ObjectId(project_id)},
        {"$set": {
            "api_key_hash": new_api_key_hash,
            "api_key_v2_hash": new_api_key_v2_hash
        }}
    )

    # Audit Log
    await log_action(user_id, "API_KEY_ROTATED", project_id)

    return {"api_key": new_api_key}

# Member Management Logic
async def add_project_member(admin_id: str, project_id: str, member_email: str, role: str) -> dict:
    collection = get_collection(COLLECTION_NAME)
    doc = await collection.find_one({"_id": ObjectId(project_id)})
    
    if not doc:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if not has_admin_access(admin_id, doc):
        raise HTTPException(status_code=403, detail="Admin access required")

    # Find user by email
    user_coll = get_collection("APMUsers")
    user = await user_coll.find_one({"email": member_email})
    if not user:
        raise HTTPException(status_code=404, detail="User with this email not found")

    user_id = str(user["_id"])
    
    # Check if already a member
    if any(m["user_id"] == user_id for m in doc.get("members", [])) or doc["owner_id"] == user_id:
        raise HTTPException(status_code=400, detail="User is already a member or owner")

    new_member = {
        "user_id": user_id,
        "email": member_email,
        "role": role
    }

    await collection.update_one(
        {"_id": ObjectId(project_id)},
        {"$push": {"members": new_member}}
    )

    # Audit Log
    await log_action(admin_id, "MEMBER_ADDED", project_id, {"target_email": member_email, "role": role})

    return {"message": "Member added successfully", "member": new_member}

async def list_project_members(user_id: str, project_id: str) -> List[dict]:
    collection = get_collection(COLLECTION_NAME)
    doc = await collection.find_one({"_id": ObjectId(project_id)})
    
    if not doc:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if not has_project_access(user_id, doc):
        raise HTTPException(status_code=403, detail="Access denied")

    members = doc.get("members", [])
    # Add owner to list for full visibility
    owner_coll = get_collection("APMUsers")
    owner = await owner_coll.find_one({"_id": ObjectId(doc["owner_id"])})
    
    all_members = [
        {"user_id": doc["owner_id"], "email": owner["email"], "role": "owner"}
    ] + members
    
    return all_members

async def remove_project_member(admin_id: str, project_id: str, target_user_id: str) -> dict:
    collection = get_collection(COLLECTION_NAME)
    doc = await collection.find_one({"_id": ObjectId(project_id)})
    
    if not doc:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if not has_admin_access(admin_id, doc):
        raise HTTPException(status_code=403, detail="Admin access required")

    await collection.update_one(
        {"_id": ObjectId(project_id)},
        {"$pull": {"members": {"user_id": target_user_id}}}
    )

    # Audit Log
    await log_action(admin_id, "MEMBER_REMOVED", project_id, {"target_user_id": target_user_id})

    return {"message": "Member removed successfully"}

async def update_member_role(admin_id: str, project_id: str, target_user_id: str, new_role: str) -> dict:
    collection = get_collection(COLLECTION_NAME)
    doc = await collection.find_one({"_id": ObjectId(project_id)})
    
    if not doc:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if not has_admin_access(admin_id, doc):
        raise HTTPException(status_code=403, detail="Admin access required")

    await collection.update_one(
        {"_id": ObjectId(project_id), "members.user_id": target_user_id},
        {"$set": {"members.$.role": new_role}}
    )

    return {"message": "Member role updated successfully"}

async def ensure_project_indexes():
    collection = get_collection(COLLECTION_NAME)
    await collection.create_index("api_key_hash", unique=True)
    await collection.create_index("api_key_v2_hash", unique=True, sparse=True) 
    await collection.create_index("owner_id")
    await collection.create_index("members.user_id")
    logger.info("[ensure_project_indexes] APMProjects indexes ensured")
