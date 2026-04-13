import secrets
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def generate_api_key() -> str:
    return secrets.token_urlsafe(32)

def hash_api_key(api_key: str) -> str:
    return pwd_context.hash(api_key)

def verify_api_key(raw: str, hashed: str) -> bool:
    return pwd_context.verify(raw, hashed)

async def find_project_by_api_key(api_key: str) -> dict:
    from app.config import get_collection
    collection = get_collection("APMProjects")
    cursor = collection.find({})
    async for doc in cursor:
        if verify_api_key(api_key, doc["api_key_hash"]):
            return doc
    return None
