import logging
from datetime import datetime, timezone
from fastapi import HTTPException
from bson import ObjectId

from app.config import get_collection
from app.models.project_model import ProjectCreate, ProjectDocument, ProjectResponse
from app.helpers.project_helper import generate_api_key, hash_api_key, get_fast_hash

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
        api_key_hash=api_key_hash,
        api_key_v2_hash=api_key_v2_hash, # Added for fast lookup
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

async def get_projects(user_id: str) -> list[ProjectResponse]:
    logger.info(f"[get_projects] START — user={user_id}")
    collection = get_collection(COLLECTION_NAME)
    cursor = collection.find({"owner_id": user_id})
    projects = []
    async for doc in cursor:
        projects.append(ProjectResponse(
            id=str(doc["_id"]),
            name=doc.get("name", ""),
            created_at=doc.get("created_at"),
            slack_webhook_url=doc.get("slack_webhook_url")
        ))
    return projects

async def get_project_by_id(user_id: str, project_id: str) -> ProjectResponse:
    collection = get_collection(COLLECTION_NAME)
    doc = await collection.find_one({"_id": ObjectId(project_id), "owner_id": user_id})
    if not doc:
        raise HTTPException(status_code=404, detail="Project not found")

    return ProjectResponse(
        id=str(doc["_id"]),
        name=doc.get("name", ""),
        created_at=doc.get("created_at"),
        slack_webhook_url=doc.get("slack_webhook_url")
    )

async def update_project(user_id: str, project_id: str, name: str, slack_webhook_url: str = None) -> ProjectResponse:
    collection = get_collection(COLLECTION_NAME)
    update_data = {}
    if name is not None:
        update_data["name"] = name
    if slack_webhook_url is not None:
        update_data["slack_webhook_url"] = slack_webhook_url

    if not update_data:
        raise HTTPException(status_code=400, detail="No valid fields to update")

    result = await collection.find_one_and_update(
        {"_id": ObjectId(project_id), "owner_id": user_id},
        {"$set": update_data},
        return_document=True
    )

    if not result:
        raise HTTPException(status_code=404, detail="Project not found")

    return ProjectResponse(
        id=str(result["_id"]),
        name=result.get("name", ""),
        created_at=result.get("created_at"),
        slack_webhook_url=result.get("slack_webhook_url")
    )

async def delete_project(user_id: str, project_id: str) -> dict:
    collection = get_collection(COLLECTION_NAME)
    
    # 1. Verify ownership and delete project
    result = await collection.delete_one({"_id": ObjectId(project_id), "owner_id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # 2. Cascade Delete: Purge events
    events_coll = get_collection("APMEvents")
    await events_coll.delete_many({"project_id": project_id})
    
    # 3. Cascade Delete: Purge alerts
    alerts_coll = get_collection("APMAlerts")
    await alerts_coll.delete_many({"project_id": project_id})

    # 4. Cleanup Redis stats (optional but good)
    from app.redis_client import get_redis_client
    redis = await get_redis_client()
    await redis.delete(f"stats:{project_id}:today")
    
    logger.info(f"[delete_project] Project and all associated data purged — id={project_id}")
    return {"message": "Project and all associated data deleted successfully"}

async def rotate_api_key(user_id: str, project_id: str) -> dict:
    logger.info(f"[rotate_api_key] START — user={user_id}, project_id={project_id}")
    collection = get_collection(COLLECTION_NAME)
    
    doc = await collection.find_one({"_id": ObjectId(project_id), "owner_id": user_id})
    if not doc:
        raise HTTPException(status_code=404, detail="Project not found")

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

    logger.info(f"[rotate_api_key] Key rotated successfully — project_id={project_id}")
    return {"api_key": new_api_key}

async def ensure_project_indexes():
    collection = get_collection(COLLECTION_NAME)
    await collection.create_index("api_key_hash", unique=True)
    
    # Using sparse=True to allow the index to build even if legacy projects 
    # (with null/missing v2 hashes) exist.
    try:
        await collection.create_index("api_key_v2_hash", unique=True, sparse=True) 
    except Exception as e:
        if "IndexOptionsConflict" in str(e) or "already exists" in str(e):
            logger.info("[project_logic] Dropping legacy v2_hash index to apply sparse option...")
            await collection.drop_index("api_key_v2_hash_1")
            await collection.create_index("api_key_v2_hash", unique=True, sparse=True)
        else:
            raise e
            
    await collection.create_index("owner_id")
    logger.info("[ensure_project_indexes] APMProjects indexes ensured (sparse unique)")
