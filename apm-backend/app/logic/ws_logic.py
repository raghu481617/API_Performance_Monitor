import uuid
import logging
import json
import asyncio
from typing import Dict, List
from fastapi import WebSocket
from app.redis_client import get_redis_client
from app.config import get_collection
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Unique ID for this server instance to prevent double-broadcasting
PROCESS_ID = str(uuid.uuid4())

class ConnectionManager:
    def __init__(self):
        # project_id -> list of websockets
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, project_id: str, websocket: WebSocket):
        await websocket.accept()
        if project_id not in self.active_connections:
            self.active_connections[project_id] = []
        self.active_connections[project_id].append(websocket)
        logger.info(f"[ws_manager] Connected to project {project_id}. Total: {len(self.active_connections[project_id])}")

    def disconnect(self, project_id: str, websocket: WebSocket):
        if project_id in self.active_connections:
            if websocket in self.active_connections[project_id]:
                self.active_connections[project_id].remove(websocket)
            if not self.active_connections[project_id]:
                del self.active_connections[project_id]
        logger.info(f"[ws_manager] Disconnected from project {project_id}")

    async def broadcast(self, project_id: str, message: dict):
        if project_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[project_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.append(connection)
            
            for conn in disconnected:
                self.disconnect(project_id, conn)

# Singleton instance
manager = ConnectionManager()

async def broadcast(project_id: str, payload: dict):
    """
    Global broadcast function. 
    1. Broadcasts locally (for same-process clients)
    2. Publishes to Redis (for multi-process clients)
    """
    # 1. Local broadcast
    await manager.broadcast(project_id, payload)
    
    # 2. Redis publish (for other API instances/processes)
    try:
        redis = await get_redis_client()
        if redis:
            message = {
                "project_id": project_id,
                "payload": payload,
                "source_id": PROCESS_ID # Mark as sent by this instance
            }
            await redis.publish("ws:broadcast", json.dumps(message))
    except Exception:
        # Silently fail if Redis is down - local broadcast already handled same-process clients
        pass

async def redis_pubsub_listener():
    """
    Listens to Redis Pub/Sub and broadcasts to the appropriate project manager.
    If Redis is down, it retries quietly.
    """
    retry_interval = 30 # Increased interval for less noise
    while True:
        try:
            redis = await get_redis_client()
            if not redis:
                await asyncio.sleep(retry_interval)
                continue
                
            pubsub = redis.pubsub()
            await pubsub.subscribe("ws:broadcast")
            
            logger.info("[ws_logic] Redis PubSub listener connected.")
            
            async for message in pubsub.listen():
                if message["type"] == "message":
                    try:
                        data = json.loads(message["data"])
                        project_id = data.get("project_id")
                        payload = data.get("payload")
                        source_id = data.get("source_id")
                        
                        # Only broadcast if it came from a DIFFERENT process
                        if project_id and payload and source_id != PROCESS_ID:
                            await manager.broadcast(project_id, payload)
                    except Exception as e:
                        logger.error(f"[ws_logic] Error in processing PubSub message: {e}")
        except Exception:
            # Catch all connection errors quietly
            # We only log this once in a while or just wait
            await asyncio.sleep(retry_interval)

async def metrics_push_loop():
    """
    Every 10 sec: compute latest metrics and push to active projects.
    Optimized: Uses Redis locking to prevent redundant pushes from multiple instances.
    """
    while True:
        await asyncio.sleep(10)
        try:
            redis = await get_redis_client()
            active_projects = list(manager.active_connections.keys())
            
            for project_id in active_projects:
                # Distributed lock: Only one process pushes for a project every 10s
                # If Redis is down, we broadcast anyway but can't use distributed locking
                lock_acquired = True
                if redis:
                    lock_acquired = await redis.set(f"lock:push:{project_id}", "1", ex=9, nx=True)
                
                if lock_acquired:
                    metrics = await compute_project_metrics(project_id)
                    # Global broadcast (local + other instances via PubSub)
                    await broadcast(project_id, {
                        "type": "metrics_update",
                        "data": metrics
                    })
        except Exception as e:
            logger.error(f"[ws_logic] Error in metrics_push_loop: {e}")

async def compute_project_metrics(project_id: str):
    """
    Internal helper to compute basic metrics for a project.
    Optimized: Uses Redis pre-aggregated stats (High Speed).
    Falls back to MongoDB for accurate historical data if Redis is empty.
    """
    try:
        redis = await get_redis_client()
        stats = None
        if redis:
            stats_key = f"stats:{project_id}:today"
            stats = await redis.hgetall(stats_key)
        
        if stats:
            total = int(stats.get(b"total_requests", 0))
            errors = int(stats.get(b"total_errors", 0))
            total_ms = float(stats.get(b"total_response_time", 0))
            return {
                "total": total,
                "errors": errors,
                "error_rate": round((errors / total) * 100, 2) if total > 0 else 0,
                "avg_ms": round(total_ms / total, 2) if total > 0 else 0,
                "source": "cache"
            }

        # Fallback to MongoDB
        coll = get_collection("APMEvents")
        start_time = datetime.utcnow() - timedelta(hours=24)
        
        pipeline = [
            {"$match": {"project_id": project_id, "timestamp": {"$gte": start_time}}},
            {"$group": {
                "_id": None,
                "total": {"$sum": 1},
                "errors": {"$sum": {"$cond": [{"$gte": ["$status_code", 400]}, 1, 0]}},
                "avg_ms": {"$avg": "$response_time_ms"}
            }}
        ]
        
        result = await coll.aggregate(pipeline).to_list(1)
        if not result:
            return {"total": 0, "errors": 0, "error_rate": 0, "avg_ms": 0}
            
        data = result[0]
        return {
            "total": data["total"],
            "errors": data["errors"],
            "error_rate": round((data["errors"] / data["total"]) * 100, 2) if data["total"] > 0 else 0,
            "avg_ms": round(data["avg_ms"], 2) if data["avg_ms"] else 0,
            "source": "db"
        }
    except Exception:
        return {"total": 0, "errors": 0, "error_rate": 0, "avg_ms": 0}
