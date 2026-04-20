import logging
from datetime import datetime, timezone, timedelta
from fastapi import HTTPException
from bson import ObjectId

from app.config import get_collection
from app.models.user_model import UserCreate, UserResponse
from app.models.auth_model import RefreshTokenDocument
from app.helpers.auth_helper import (
    hash_password, verify_password, create_access_token, create_refresh_token,
    hash_token, verify_token_hash, decode_refresh_token, REFRESH_TOKEN_EXPIRE_DAYS
)

logger = logging.getLogger(__name__)

COLLECTION_NAME = "APMUsers"
REFRESH_TOKEN_COLLECTION = "APMRefreshTokens"


async def register_user(user_data: UserCreate) -> UserResponse:
    logger.info(f"[register_user] START — email={user_data.email}")

    collection = get_collection(COLLECTION_NAME)

    # Step 1: Check if email already exists
    existing = await collection.find_one({"email": user_data.email})
    if existing:
        logger.warning(f"[register_user] Email already exists: {user_data.email}")
        raise HTTPException(status_code=400, detail="Email already registered")

    # Step 2: Hash password
    password_hash = hash_password(user_data.password)

    # Step 3: Build document
    user_doc = {
        "name": user_data.name,
        "email": user_data.email,
        "password_hash": password_hash,
        "created_at": datetime.now(timezone.utc),
    }

    # Step 4: Insert into MongoDB
    result = await collection.insert_one(user_doc)
    logger.info(f"[register_user] User created — id={result.inserted_id}")

    # Step 5: Return UserResponse
    return UserResponse(
        id=str(result.inserted_id),
        name=user_data.name,
        email=user_data.email,
        created_at=user_doc["created_at"],
    )


async def login_user(email: str, password: str) -> dict:
    logger.info(f"[login_user] START — email={email}")

    collection = get_collection(COLLECTION_NAME)

    # Step 1: Find user by email
    user = await collection.find_one({"email": email})
    if not user:
        logger.warning(f"[login_user] User not found: {email}")
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Step 2: Verify password
    if not verify_password(password, user["password_hash"]):
        logger.warning(f"[login_user] Password mismatch for: {email}")
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Step 3: Generate JWT token
    token_data = {
        "sub": str(user["_id"]),
        "email": user["email"],
    }
    access_token = create_access_token(data=token_data)
    refresh_token = create_refresh_token(data=token_data)
    logger.info(f"[login_user] Tokens generated for: {email}")

    # Store refresh token in DB
    rt_collection = get_collection(REFRESH_TOKEN_COLLECTION)
    expires_at = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    rt_doc = RefreshTokenDocument(
        user_id=str(user["_id"]),
        refresh_token_hash=hash_token(refresh_token),
        expires_at=expires_at,
        created_at=datetime.now(timezone.utc)
    )
    await rt_collection.insert_one(rt_doc.model_dump())

    # Step 4: Return tokens and user info
    return {
        "access_token": access_token,
        "refresh_token": refresh_token, # Still return for now, but router will also set cookie
        "token_type": "bearer",
        "user": {
            "id": str(user["_id"]),
            "name": user.get("name", ""),
            "email": user["email"]
        }
    }


async def refresh_access_token(refresh_token: str) -> dict:
    logger.info("[refresh_access_token] START")
    try:
        payload = decode_refresh_token(refresh_token)
        user_id = payload.get("sub")
        email = payload.get("email")
        if not user_id or not email:
            raise HTTPException(status_code=401, detail="Invalid token payload")
    except Exception as e:
        logger.warning(f"[refresh_access_token] Decode failed: {e}")
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")

    rt_collection = get_collection(REFRESH_TOKEN_COLLECTION)
    
    cursor = rt_collection.find({"user_id": user_id, "is_revoked": False})
    token_doc = None
    async for doc in cursor:
        if verify_token_hash(refresh_token, doc["refresh_token_hash"]):
            if doc["expires_at"].replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
                continue
            token_doc = doc
            break

    if not token_doc:
        logger.warning(f"[refresh_access_token] No valid session found for user: {user_id}")
        raise HTTPException(status_code=401, detail="Session expired or invalid")

    # Revoke old token
    await rt_collection.update_one({"_id": token_doc["_id"]}, {"$set": {"is_revoked": True}})

    # Generate new tokens
    token_data = {"sub": user_id, "email": email}
    new_access_token = create_access_token(data=token_data)
    new_refresh_token = create_refresh_token(data=token_data)

    # Store new token
    expires_at = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    new_rt_doc = RefreshTokenDocument(
        user_id=user_id,
        refresh_token_hash=hash_token(new_refresh_token),
        expires_at=expires_at,
        created_at=datetime.now(timezone.utc)
    )
    await rt_collection.insert_one(new_rt_doc.model_dump())
    
    # Fetch user info to return in response
    user_coll = get_collection(COLLECTION_NAME)
    user = await user_coll.find_one({"_id": ObjectId(user_id)})
    
    logger.info(f"[refresh_access_token] Token rotated for user: {user_id}")
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
        "user": {
            "id": str(user["_id"]),
            "name": user.get("name", ""),
            "email": user["email"]
        }
    }


async def logout_user(refresh_token: str) -> dict:
    logger.info("[logout_user] START")
    try:
        payload = decode_refresh_token(refresh_token)
        user_id = payload.get("sub")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    rt_collection = get_collection(REFRESH_TOKEN_COLLECTION)
    cursor = rt_collection.find({"user_id": user_id, "is_revoked": False})
    async for doc in cursor:
        if verify_token_hash(refresh_token, doc["refresh_token_hash"]):
            await rt_collection.update_one({"_id": doc["_id"]}, {"$set": {"is_revoked": True}})
            logger.info(f"[logout_user] Token revoked for user: {user_id}")
            return {"message": "Logged out successfully"}
    
    raise HTTPException(status_code=401, detail="Invalid token or already logged out")


async def ensure_indexes():
    """Create required indexes on collections."""
    collection = get_collection(COLLECTION_NAME)
    await collection.create_index("email", unique=True)
    
    rt_collection = get_collection(REFRESH_TOKEN_COLLECTION)
    await rt_collection.create_index("user_id")
    await rt_collection.create_index("expires_at", expireAfterSeconds=0)
    
    logger.info("[ensure_indexes] APMUsers and APMRefreshTokens indexes ensured")
