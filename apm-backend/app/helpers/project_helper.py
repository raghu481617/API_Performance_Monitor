import secrets
import hashlib
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def generate_api_key() -> str:
    # Generate a long secure key
    return f"apm_pk_{secrets.token_urlsafe(32)}"

def get_fast_hash(api_key: str) -> str:
    """Deterministic hash for O(1) DB lookup."""
    return hashlib.sha256(api_key.encode()).hexdigest()

def hash_api_key(api_key: str) -> str:
    # We still keep bcrypt for the "password" aspect if needed, 
    # but for API keys, the SHA256 hash is our primary lookup.
    return pwd_context.hash(api_key)

def verify_api_key(raw: str, hashed: str) -> bool:
    return pwd_context.verify(raw, hashed)

async def find_project_by_api_key(api_key: str) -> dict:
    from app.config import get_collection
    collection = get_collection("APMProjects")
    
    # 1. High-Speed Lookup (O(1)) - For new/updated projects
    fast_hash = get_fast_hash(api_key)
    project = await collection.find_one({"api_key_v2_hash": fast_hash})
    
    if project:
        return project

    # 2. Legacy Fallback (O(N)) - For old projects that haven't rotated keys yet
    # We only do this if the fast lookup fails to ensure backward compatibility.
    # We filter for projects that don't have the v2 hash to minimize bcrypt runs.
    cursor = collection.find({"api_key_v2_hash": {"$exists": False}})
    async for doc in cursor:
        if verify_api_key(api_key, doc["api_key_hash"]):
            return doc
            
    return None
