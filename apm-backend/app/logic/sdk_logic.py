import logging
import json
from datetime import datetime
from typing import List
from app.helpers.helper import check_rate_limit_wrapper, validate_event
from app.redis_client import get_redis_client
from app.config import get_collection
from app.models.event_model import EventCreate

logger = logging.getLogger(__name__)

async def validate_sdk_request(project_info: dict) -> dict:
    """
    Validates SDK request, logs start, and checks rate limits.
    """
    project_id = project_info["project_id"]
    logger.info(f"[sdk_logic] Validating SDK request for project_id={project_id}")
    await check_rate_limit_wrapper(project_id, limit=10000)
    return {
        "status": "ok",
        "project_id": project_id,
        "project_name": project_info.get("name")
    }

async def ingest_event(project_id: str, event_data: dict) -> dict:
    """
    Pushes a single event to Redis Stream.
    """
    logger.info(f"[sdk_logic] Ingesting single event for project_id={project_id}")
    
    # Validation
    validate_event(event_data)
    
    # Enrich
    event_payload = {
        "project_id": project_id,
        "method": str(event_data["method"]),
        "endpoint": str(event_data["endpoint"]),
        "status_code": int(event_data["status_code"]),
        "response_time_ms": float(event_data["response_time_ms"]),
        "error_message": str(event_data.get("error_message", "")),
        "tags": json.dumps(event_data.get("tags", {})),
        "timestamp": datetime.utcnow().isoformat()
    }
    
    redis = await get_redis_client()
    # Push to Redis Stream
    await redis.xadd("stream:events", event_payload)
    
    return {"status": "accepted"}

async def ingest_batch(project_id: str, events: List[EventCreate]) -> dict:
    """
    Pushes a batch of events to Redis Stream.
    """
    logger.info(f"[sdk_logic] Ingesting batch of {len(events)} events for project_id={project_id}")
    
    redis = await get_redis_client()
    accepted = 0
    rejected = 0
    
    for event in events:
        try:
            event_dict = event.dict()
            validate_event(event_dict)
            
            event_payload = {
                "project_id": project_id,
                "method": str(event_dict["method"]),
                "endpoint": str(event_dict["endpoint"]),
                "status_code": int(event_dict["status_code"]),
                "response_time_ms": float(event_dict["response_time_ms"]),
                "error_message": str(event_dict.get("error_message", "")),
                "tags": json.dumps(event_dict.get("tags", {})),
                "timestamp": datetime.utcnow().isoformat()
            }
            
            await redis.xadd("stream:events", event_payload)
            accepted += 1
        except Exception as e:
            logger.error(f"[sdk_logic] Batch item rejected: {e}")
            rejected += 1
            
    return {"accepted": accepted, "rejected": rejected}

async def ensure_event_indexes():
    """
    Ensures indexes for the APMEvents collection.
    Includes a 90-day TTL index for automatic data cleanup.
    """
    collection = get_collection("APMEvents")
    await collection.create_index([("project_id", 1)])
    
    # TTL Index: 90 days = 7,776,000 seconds
    try:
        await collection.create_index(
            [("timestamp", 1)], 
            expireAfterSeconds=7776000 
        )
    except Exception as e:
        # If options conflict (e.g. existing index without TTL), drop and recreate
        if "IndexOptionsConflict" in str(e) or "already exists with the same name" in str(e):
            logger.info("[sdk_logic] Dropping legacy timestamp index to apply TTL...")
            await collection.drop_index("timestamp_1")
            await collection.create_index(
                [("timestamp", 1)], 
                expireAfterSeconds=7776000 
            )
        else:
            raise e
            
    logger.info("[sdk_logic] APMEvents indexes ensured (including 90-day TTL)")
