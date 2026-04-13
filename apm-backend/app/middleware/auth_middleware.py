import logging
from fastapi import HTTPException, Header
from jose import JWTError
from app.helpers.auth_helper import decode_access_token

logger = logging.getLogger(__name__)


async def check_user_authorization(authorization: str = Header(...)) -> dict:
    """
    Validates Bearer JWT token from Authorization header.
    Returns decoded payload: { user_id, email }
    """
    if not authorization.startswith("Bearer "):
        logger.warning("[auth_middleware] Missing or malformed Authorization header")
        raise HTTPException(status_code=401, detail="Invalid authorization header format")

    token = authorization.split(" ", 1)[1]

    try:
        payload = decode_access_token(token)

        if payload.get("type") == "refresh":
            logger.warning("[auth_middleware] Refresh token used as access token")
            raise HTTPException(status_code=401, detail="Refresh token cannot be used as access token")

        user_id = payload.get("sub")
        email = payload.get("email")

        if not user_id or not email:
            logger.warning("[auth_middleware] Token missing required fields")
            raise HTTPException(status_code=401, detail="Invalid token payload")

        logger.info(f"[auth_middleware] Authorized — user_id={user_id}, email={email}")
        return {"user_id": user_id, "email": email}

    except JWTError as e:
        logger.error(f"[auth_middleware] JWT validation failed: {e}")
        raise HTTPException(status_code=401, detail="Token is invalid or expired")
