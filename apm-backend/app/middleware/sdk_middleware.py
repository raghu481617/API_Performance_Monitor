import logging
from fastapi import Header, HTTPException
from app.config import get_collection
from app.helpers.project_helper import verify_api_key

logger = logging.getLogger(__name__)

async def check_sdk_authorization(x_api_key: str = Header(..., alias="X-API-Key")) -> dict:
    if not x_api_key:
        logger.warning("[sdk_middleware] Missing X-API-Key header")
        raise HTTPException(status_code=401, detail="Missing API Key")

    from app.helpers.project_helper import find_project_by_api_key
    project = await find_project_by_api_key(x_api_key)
    
    if project:
        logger.info(f"[sdk_middleware] SDK Authorized — project_id={project['_id']}, name={project.get('name')}")
        return {
            "project_id": str(project["_id"]),
            "name": project.get("name")
        }

    logger.warning("[sdk_middleware] Invalid X-API-Key provided")
    raise HTTPException(status_code=401, detail="Invalid API Key")
