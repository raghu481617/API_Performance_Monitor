import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from app.logic.ws_logic import manager
from app.helpers.auth_helper import decode_access_token
from app.config import get_collection
from bson import ObjectId

logger = logging.getLogger(__name__)

class WSRouter:
    def __init__(self):
        self.router = APIRouter(prefix="/api/v1/ws", tags=["Real-time"])
        self.setup_routes()

    def setup_routes(self):
        self.router.add_api_route("/projects/{project_id}", self.websocket_endpoint) # Placeholder for docs
        # Note: add_api_route doesn't support websockets directly in FastAPI router classes easily.
        # We will expose it manually if needed, but for now we use the decorator style internally or register it in main.
        pass

# Since WS needs special handling, we'll implement the endpoint as a function
ws_router = APIRouter(prefix="/api/v1/ws", tags=["Real-time"])

@ws_router.websocket("/projects/{project_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    project_id: str,
    token: str = Query(...)
):
    # 1. Auth Validation
    try:
        payload = decode_access_token(token)
        user_id = payload.get("user_id")
    except Exception:
        await websocket.close(code=4001) # Unauthorized
        return

    # 2. Ownership Validation
    coll = get_collection("APMProjects")
    project = await coll.find_one({"_id": ObjectId(project_id), "owner_id": user_id})
    if not project:
        await websocket.close(code=4003) # Forbidden
        return

    # 3. Connection
    await manager.connect(project_id, websocket)
    
    try:
        while True:
            # Keep connection alive + handle any incoming client messages (optional)
            data = await websocket.receive_text()
            # Echo back or ignore
            await websocket.send_json({"type": "ping", "data": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(project_id, websocket)
    except Exception as e:
        logger.error(f"[ws_router] WebSocket error: {e}")
        manager.disconnect(project_id, websocket)
