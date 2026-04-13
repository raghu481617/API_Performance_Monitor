import logging
import math
from datetime import datetime
from typing import Optional
from fastapi import HTTPException
from app.config import get_collection
from bson import ObjectId

logger = logging.getLogger(__name__)

async def get_events(
    user_id: str,
    project_id: str,
    page: int = 1,
    limit: int = 50,
    status_code: Optional[int] = None,
    endpoint: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None
):
    """
    Fetches events for a specific project with filtering and pagination.
    Validates project ownership.
    """
    projects_coll = get_collection("APMProjects")
    events_coll = get_collection("APMEvents")

    # 1. Ownership Validation
    project = await projects_coll.find_one({"_id": ObjectId(project_id), "owner_id": user_id})
    if not project:
        logger.warning(f"[events_logic] Unauthorized access attempt: user={user_id}, project={project_id}")
        raise HTTPException(status_code=404, detail="Project not found or unauthorized")

    # 2. Build Query
    query = {"project_id": project_id}

    if status_code is not None:
        query["status_code"] = status_code
    
    if endpoint:
        query["endpoint"] = {"$regex": endpoint, "$options": "i"} # Case-insensitive search
    
    if date_from or date_to:
        query["timestamp"] = {}
        if date_from:
            query["timestamp"]["$gte"] = date_from
        if date_to:
            query["timestamp"]["$lte"] = date_to

    # 3. Pagination Logic
    skip = (page - 1) * limit
    
    # 4. Fetch Data
    cursor = events_coll.find(query).sort("timestamp", -1).skip(skip).limit(limit)
    total = await events_coll.count_documents(query)
    
    events = []
    async for doc in cursor:
        events.append({
            "id": str(doc["_id"]),
            "method": doc.get("method", "UNKNOWN"),
            "endpoint": doc.get("endpoint"),
            "status_code": doc.get("status_code"),
            "response_time_ms": doc.get("response_time_ms"),
            "timestamp": doc.get("timestamp"),
            "error_message": doc.get("error_message"),
            "tags": doc.get("tags")
        })

    pages = math.ceil(total / limit) if total > 0 else 0

    return {
        "events": events,
        "total": total,
        "page": page,
        "pages": pages
    }
