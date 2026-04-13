import logging
import json
from typing import Dict, List
from fastapi import WebSocket
from app.redis_client import get_redis_client

logger = logging.getLogger(__name__)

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
            self.active_connections[project_id].remove(websocket)
            if not self.active_connections[project_id]:
                del self.active_connections[project_id]
        logger.info(f"[ws_manager] Disconnected from project {project_id}")

    async def broadcast(self, project_id: str, message: dict):
        if project_id in self.active_connections:
            # Create disconnected list to cleanup during iteration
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

async def redis_pubsub_listener():
    """
    Listens to Redis Pub/Sub and broadcasts to the appropriate project manager.
    Includes retry logic if Redis is down.
    """
    import asyncio
    while True:
        try:
            redis = await get_redis_client()
            pubsub = redis.pubsub()
            await pubsub.subscribe("ws:broadcast")
            
            logger.info("[ws_logic] Redis PubSub listener connected to channel 'ws:broadcast'")
            
            async for message in pubsub.listen():
                if message["type"] == "message":
                    try:
                        data = json.loads(message["data"])
                        project_id = data.get("project_id")
                        payload = data.get("payload")
                        if project_id and payload:
                            await manager.broadcast(project_id, payload)
                    except Exception as e:
                        logger.error(f"[ws_logic] Error in processing PubSub message: {e}")
        except Exception as e:
            logger.error(f"[ws_logic] Redis Connection Error in PubSub listener: {e}. Retrying in 10s...")
            await asyncio.sleep(10)
