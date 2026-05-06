from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "apm_db"
    REDIS_URL: str = "redis://localhost:6379"
    
    # CRITICAL: Override this in production .env
    JWT_SECRET: str = "change-me-in-production-for-security"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding='utf-8', extra='ignore')

settings = Settings()

def get_collection(name: str):
    from app.database import db
    return db[name]
