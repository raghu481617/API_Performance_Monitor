from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "apm_db"
    REDIS_URL: str = "redis://localhost:6379"
    JWT_SECRET: str = "super-secret-key"

    class Config:
        env_file = ".env"

settings = Settings()

def get_collection(name: str):
    from app.database import db
    return db[name]
