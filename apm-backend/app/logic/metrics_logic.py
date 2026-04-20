import logging
import json
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, List
from fastapi import HTTPException
from app.config import get_collection
from app.redis_client import get_redis_client
from bson import ObjectId
from app.helpers.auth_helper import has_project_access

logger = logging.getLogger(__name__)

def get_time_range(range_str: str) -> datetime:
    now = datetime.utcnow()
    if range_str == "1h": return now - timedelta(hours=1)
    if range_str == "6h": return now - timedelta(hours=6)
    if range_str == "24h": return now - timedelta(hours=24)
    if range_str == "7d": return now - timedelta(days=7)
    return now - timedelta(hours=24)

async def check_cache(key: str):
    try:
        redis = await get_redis_client()
        if not redis:
            return None
        cached = await redis.get(key)
        if cached:
            return json.loads(cached)
    except Exception as e:
        logger.warning(f"Cache check failed: {e}")
    return None

async def set_cache(key: str, data: any, ttl: int = 300):
    try:
        redis = await get_redis_client()
        if not redis:
            return
        await redis.setex(key, ttl, json.dumps(data, default=str))
    except Exception as e:
        logger.warning(f"Cache set failed: {e}")

async def validate_ownership(user_id: str, project_id: str):
    if not project_id or not ObjectId.is_valid(project_id):
        raise HTTPException(status_code=400, detail="Invalid project ID format")
    
    coll = get_collection("APMProjects")
    project = await coll.find_one({"_id": ObjectId(project_id)})
    if not project or not has_project_access(user_id, project):
        raise HTTPException(status_code=403, detail="Project not found or access denied")

async def get_metrics(user_id: str, project_id: str, range_str: str):
    cache_key = f"metrics:{project_id}:{range_str}:overall"
    cached = await check_cache(cache_key)
    if cached: return cached

    await validate_ownership(user_id, project_id)
    coll = get_collection("APMEvents")
    start_time = get_time_range(range_str)

    pipeline = [
        {"$match": {"project_id": project_id, "timestamp": {"$gte": start_time}}},
        {"$group": {
            "_id": None,
            "total": {"$sum": 1},
            "errors": {"$sum": {"$cond": [{"$gte": ["$status_code", 400]}, 1, 0]}},
            "avg_ms": {"$avg": "$response_time_ms"},
            "latencies": {"$push": "$response_time_ms"}
        }}
    ]

    result = await coll.aggregate(pipeline).to_list(1)
    if not result:
        return {"total": 0, "errors": 0, "error_rate": 0, "avg_ms": 0, "p50": 0, "p95": 0, "p99": 0}

    data = result[0]
    latencies = sorted(data["latencies"])
    
    metrics = {
        "total": data["total"],
        "errors": data["errors"],
        "error_rate": (data["errors"] / data["total"]) * 100 if data["total"] > 0 else 0,
        "avg_ms": round(data["avg_ms"], 2),
        "p50": round(float(np.percentile(latencies, 50)), 2) if latencies else 0,
        "p95": round(float(np.percentile(latencies, 95)), 2) if latencies else 0,
        "p99": round(float(np.percentile(latencies, 99)), 2) if latencies else 0
    }

    await set_cache(cache_key, metrics)
    return metrics

async def get_timeseries(user_id: str, project_id: str, range_str: str, interval: str):
    cache_key = f"metrics:{project_id}:{range_str}:{interval}:timeseries"
    cached = await check_cache(cache_key)
    if cached: return cached

    await validate_ownership(user_id, project_id)
    coll = get_collection("APMEvents")
    start_time = get_time_range(range_str)

    # Simplified bucketing logic using $dateTrunc
    # interval mapping to dateTrunc unit
    unit = "minute" if interval == "1min" else "hour"
    if interval == "5min":
        # 5min needs manual grouping logic ideally, but for now let's use minute as unit
        # and adjust if needed.
        pass

    pipeline = [
        {"$match": {"project_id": project_id, "timestamp": {"$gte": start_time}}},
        {"$group": {
            "_id": {"$dateTrunc": {"date": "$timestamp", "unit": unit}},
            "requests": {"$sum": 1},
            "errors": {"$sum": {"$cond": [{"$gte": ["$status_code", 400]}, 1, 0]}},
            "latencies": {"$push": "$response_time_ms"}
        }},
        {"$sort": {"_id": 1}}
    ]

    cursor = coll.aggregate(pipeline)
    points = []
    async for doc in cursor:
        latencies = sorted(doc["latencies"])
        points.append({
            "time": doc["_id"],
            "requests": doc["requests"],
            "errors": doc["errors"],
            "p50": round(float(np.percentile(latencies, 50)), 2) if latencies else 0,
            "p95": round(float(np.percentile(latencies, 95)), 2) if latencies else 0,
            "p99": round(float(np.percentile(latencies, 99)), 2) if latencies else 0
        })

    await set_cache(cache_key, points)
    return points

async def get_endpoints(user_id: str, project_id: str, range_str: str, limit: int = 20):
    cache_key = f"metrics:{project_id}:{range_str}:{limit}:endpoints"
    cached = await check_cache(cache_key)
    if cached: return cached

    await validate_ownership(user_id, project_id)
    coll = get_collection("APMEvents")
    start_time = get_time_range(range_str)

    pipeline = [
        {"$match": {"project_id": project_id, "timestamp": {"$gte": start_time}}},
        {"$group": {
            "_id": "$endpoint",
            "requests": {"$sum": 1},
            "errors": {"$sum": {"$cond": [{"$gte": ["$status_code", 400]}, 1, 0]}},
            "avg_ms": {"$avg": "$response_time_ms"},
            "latencies": {"$push": "$response_time_ms"}
        }},
        {"$project": {
            "endpoint": "$_id",
            "requests": 1,
            "error_rate": {"$multiply": [{"$divide": ["$errors", "$requests"]}, 100]},
            "avg_ms": {"$round": ["$avg_ms", 2]},
            "latencies": 1
        }},
        {"$sort": {"requests": -1}},
        {"$limit": limit}
    ]

    cursor = coll.aggregate(pipeline)
    stats = []
    async for doc in cursor:
        latencies = sorted(doc["latencies"])
        stats.append({
            "endpoint": doc["endpoint"],
            "requests": doc["requests"],
            "error_rate": round(doc["error_rate"], 2),
            "avg_ms": doc["avg_ms"],
            "p99": round(float(np.percentile(latencies, 99)), 2) if latencies else 0
        })

    await set_cache(cache_key, stats)
    return stats

async def get_status_code_distribution(user_id: str, project_id: str, range_str: str):
    cache_key = f"metrics:{project_id}:{range_str}:statuscodes"
    cached = await check_cache(cache_key)
    if cached: return cached

    await validate_ownership(user_id, project_id)
    coll = get_collection("APMEvents")
    start_time = get_time_range(range_str)

    pipeline = [
        {"$match": {"project_id": project_id, "timestamp": {"$gte": start_time}}},
        {"$group": {
            "_id": {"$subtract": ["$status_code", {"$mod": ["$status_code", 100]}]},
            "count": {"$sum": 1}
        }}
    ]

    cursor = coll.aggregate(pipeline)
    distribution = {"2xx": 0, "3xx": 0, "4xx": 0, "5xx": 0}
    async for doc in cursor:
        prefix = f"{int(doc['_id'] // 100)}xx"
        if prefix in distribution:
            distribution[prefix] = doc["count"]

    await set_cache(cache_key, distribution)
    return distribution
