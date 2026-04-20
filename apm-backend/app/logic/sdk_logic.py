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

async def calculate_latency_bucket(ms: float) -> str:
    if ms < 100: return "fast"
    if ms < 500: return "average"
    return "slow"

async def ingest_event(project_id: str, event_data: dict) -> dict:
    """
    Directly persists event, creates a log entry, and updates aggregated metrics.
    Bypasses Redis worker for immediate consistency.
    """
    logger.info(f"[sdk_logic] Processing and aggregating event for project_id={project_id}")
    
    # 1. Validation
    validate_event(event_data)
    
    # 2. Preparation
    timestamp = datetime.utcnow()
    ms = float(event_data["response_time_ms"])
    status_code = int(event_data["status_code"])
    is_error = status_code >= 400
    latency_bucket = await calculate_latency_bucket(ms)
    
    event_payload = {
        "project_id": project_id,
        "method": str(event_data["method"]),
        "endpoint": str(event_data["endpoint"]),
        "status_code": status_code,
        "response_time_ms": ms,
        "latency_bucket": latency_bucket,
        "is_error": is_error,
        "error_message": str(event_data.get("error_message", "")),
        "tags": event_data.get("tags", {}),
        "timestamp": timestamp
    }
    
    # 3. Direct Persistence (Raw Event)
    events_coll = get_collection("APMEvents")
    result = await events_coll.insert_one(event_payload)
    event_id = str(result.inserted_id)

    # 4. Create dedicated Log Entry (APMLogs)
    logs_coll = get_collection("APMLogs")
    await logs_coll.insert_one({
        "project_id": project_id,
        "event_id": event_id,
        "method": event_payload["method"],
        "endpoint": event_payload["endpoint"],
        "status_code": status_code,
        "response_time_ms": ms,
        "timestamp": timestamp,
        "metadata": event_payload["tags"]
    })

    # 5. Atomic Metrics Update (APMMetrics)
    metrics_coll = get_collection("APMMetrics")
    await metrics_coll.update_one(
        {"project_id": project_id},
        {
            "$inc": {
                "total_requests": 1,
                "error_count": 1 if is_error else 0,
                "total_latency_ms": ms
            },
            "$set": {
                "last_event_at": timestamp
            }
        },
        upsert=True
    )
    
    # 6. Real-time Broadcast (WebSocket)
    try:
        from app.logic.ws_logic import broadcast
        await broadcast(project_id, {
            "type": "new_event",
            "data": {
                "id": event_id,
                "method": event_payload["method"],
                "endpoint": event_payload["endpoint"],
                "status_code": status_code,
                "response_time_ms": ms,
                "latency_bucket": latency_bucket,
                "is_error": is_error,
                "timestamp": timestamp.isoformat()
            }
        })
    except Exception as e:
        logger.error(f"[sdk_logic] Broadcast failed: {e}")

    return {"status": "success", "id": event_id}

async def ingest_batch(project_id: str, events: List[EventCreate]) -> dict:
    """
    Directly persists a batch of events to MongoDB.
    """
    logger.info(f"[sdk_logic] Batch processing {len(events)} events (Direct Save)")
    
    coll = get_collection("APMEvents")
    timestamp = datetime.utcnow()
    
    docs = []
    for event in events:
        try:
            event_dict = event.dict()
            validate_event(event_dict)
            
            ms = float(event_dict["response_time_ms"])
            docs.append({
                "project_id": project_id,
                "method": str(event_dict["method"]),
                "endpoint": str(event_dict["endpoint"]),
                "status_code": int(event_dict["status_code"]),
                "response_time_ms": ms,
                "latency_bucket": await calculate_latency_bucket(ms),
                "is_error": int(event_dict["status_code"]) >= 400,
                "error_message": str(event_dict.get("error_message", "")),
                "tags": event_dict.get("tags", {}),
                "timestamp": timestamp
            })
        except:
            continue
            
    if docs:
        await coll.insert_many(docs)
        
    return {"accepted": len(docs), "rejected": len(events) - len(docs)}

async def ensure_event_indexes():
    """
    Ensures indexes for the APMEvents, APMLogs, and APMMetrics collections.
    """
    # Events Indexes
    events_coll = get_collection("APMEvents")
    await events_coll.create_index([("project_id", 1)])
    await events_coll.create_index([("timestamp", 1)], expireAfterSeconds=7776000)
    
    # Logs Indexes
    logs_coll = get_collection("APMLogs")
    await logs_coll.create_index([("project_id", 1), ("timestamp", -1)])
    await logs_coll.create_index([("timestamp", 1)], expireAfterSeconds=2592000) # 30-day retention for logs

    # Metrics Indexes
    metrics_coll = get_collection("APMMetrics")
    await metrics_coll.create_index([("project_id", 1)], unique=True)
            
    logger.info("[sdk_logic] All processing indexes (Events, Logs, Metrics) ensured.")
