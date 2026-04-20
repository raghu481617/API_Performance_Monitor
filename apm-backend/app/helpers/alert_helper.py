from typing import List
import logging

logger = logging.getLogger(__name__)

def calculate_error_rate(events: List[dict]) -> float:
    """
    Calculates the error rate (4xx and 5xx) from a list of events.
    """
    if not events:
        return 0.0
    
    errors = sum(1 for e in events if e.get("status_code", 200) >= 400)
    return errors / len(events)

def calculate_avg_latency(events: List[dict]) -> float:
    """
    Calculates the average response time (ms) from a list of events.
    """
    if not events:
        return 0.0
    
    total_latency = sum(e.get("response_time_ms", 0) for e in events)
    return total_latency / len(events)

async def should_trigger_alert(redis_client, alert_id: str, cooldown_seconds: int = 120) -> bool:
    """
    Checks Redis to see if an alert should be triggered based on cooldown.
    Returns True if allowed, False otherwise.
    """
    key = f"alert:last_triggered:{alert_id}"
    try:
        if await redis_client.get(key):
            return False
        
        # If not present, we will trigger it (Caller must set the key after triggering)
        return True
    except Exception as e:
        logger.error(f"Error checking alert cooldown in Redis: {e}")
        return True # Default to triggering if Redis is down
async def calculate_rolling_avg(project_id: str, metric_type: str, window_minutes: int = 60) -> float:
    """
    Calculates the rolling average of a metric over a historical window.
    """
    from app.config import get_collection
    from datetime import datetime, timedelta
    
    events_coll = get_collection("APMEvents")
    start_time = datetime.utcnow() - timedelta(minutes=window_minutes)
    
    pipeline = [
        {"$match": {"project_id": project_id, "timestamp": {"$gte": start_time}}},
        {"$group": {
            "_id": None,
            "avg_val": {"$avg": "$response_time_ms" if metric_type == "latency" else {"$cond": [{"$gte": ["$status_code", 400]}, 1, 0]}}
        }}
    ]
    
    result = await events_coll.aggregate(pipeline).to_list(1)
    if not result or not result[0]["avg_val"]:
        return 0.0
    return result[0]["avg_val"]
