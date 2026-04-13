from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings
import logging

logger = logging.getLogger(__name__)

import certifi

ca = certifi.where()

client: AsyncIOMotorClient = None
db = None

async def init_db():
    global client, db
    try:
        client = AsyncIOMotorClient(settings.MONGODB_URL, tlsAllowInvalidCertificates=True)
        db = client[settings.MONGODB_DB_NAME]
        logger.info("Connected to MongoDB successfully")
    except Exception as e:
        logger.error(f"Could not connect to MongoDB: {e}")
        raise e
