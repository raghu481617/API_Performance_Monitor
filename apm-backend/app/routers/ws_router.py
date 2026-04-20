import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from app.logic.ws_logic import manager
from app.helpers.auth_helper import decode_access_token
from app.config import get_collection
from bson import ObjectId

logger = logging.getLogger(__name__)

ws_router = APIRouter(prefix="/ws", tags=["Real-time"])

@ws_router.websocket("/projects/{project_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    project_id: str,
    token: str = Query(...)
):
    # 1. Auth Validation
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub") # Use 'sub' as defined in auth_logic
        if not user_id:
            await websocket.close(code=4001)
            return
    except Exception as e:
        logger.error(f"[ws_router] Auth failed: {e}")
        await websocket.close(code=4001) # Unauthorized
        return

    # 2. Project Access Validation (RBAC)
    try:
        from app.helpers.auth_helper import has_project_access
        coll = get_collection("APMProjects")
        project = await coll.find_one({"_id": ObjectId(project_id)})
        
        if not project or not has_project_access(user_id, project):
            logger.warning(f"[ws_router] Access denied for user {user_id} on project {project_id}")
            await websocket.close(code=4003) # Forbidden
            return
    except Exception as e:
        logger.error(f"[ws_router] Project validation error: {e}")
        await websocket.close(code=4000)
        return

    # 3. Connection
    await manager.connect(project_id, websocket)
    
    try:
        while True:
            # Keep connection alive + handle any incoming client messages (optional)
            # We use receive_text() to wait for client to close or send data
            await websocket.receive_text()
            # We don't necessarily need to respond to messages here, 
            # but we can implement a heartbeat/ping-pong if needed.
    except WebSocketDisconnect:
        manager.disconnect(project_id, websocket)
    except Exception as e:
        logger.error(f"[ws_router] WebSocket error for project {project_id}: {e}")
        manager.disconnect(project_id, websocket)
