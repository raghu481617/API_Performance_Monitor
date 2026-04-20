import logging
from datetime import datetime
from typing import Optional, Any, Dict
from app.config import get_collection

logger = logging.getLogger(__name__)

async def log_action(
    user_id: str,
    action: str,
    project_id: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None
):
    """
    Asynchronously records an administrative action for audit purposes.
    """
    try:
        audit_coll = get_collection("AuditLogs")
        
        log_entry = {
            "user_id": user_id,
            "action": action,
            "project_id": project_id,
            "timestamp": datetime.utcnow(),
            "metadata": metadata or {}
        }
        
        await audit_coll.insert_one(log_entry)
        logger.info(f"[audit] {action} logged for user {user_id}")
    except Exception as e:
        logger.error(f"[audit] Failed to log action {action}: {e}")

async def get_audit_logs(
    project_id: Optional[str] = None,
    user_id: Optional[str] = None,
    limit: int = 50,
    skip: int = 0
):
    """
    Retrieves audit logs with optional filtering and pagination.
    """
    try:
        audit_coll = get_collection("AuditLogs")
        query = {}
        if project_id:
            query["project_id"] = project_id
        if user_id:
            query["user_id"] = user_id
            
        cursor = audit_coll.find(query).sort("timestamp", -1).skip(skip).limit(limit)
        logs = await cursor.to_list(length=limit)
        
        # Convert ObjectId and datetime for JSON serialization
        for log in logs:
            log["_id"] = str(log["_id"])
            log["timestamp"] = log["timestamp"].isoformat()
            
        return logs
    except Exception as e:
        logger.error(f"[audit] Failed to fetch logs: {e}")
        return []

async def ensure_audit_indexes():
    """
    Ensures high-performance indexes for audit log queries.
    """
    audit_coll = get_collection("AuditLogs")
    await audit_coll.create_index([("project_id", 1), ("timestamp", -1)])
    await audit_coll.create_index([("user_id", 1), ("timestamp", -1)])
    logger.info("[audit] AuditLog indexes ensured.")
