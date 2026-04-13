from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ProjectCreate(BaseModel):
    name: str
    slack_webhook_url: Optional[str] = None

class ProjectDocument(BaseModel):
    name: str
    owner_id: str
    api_key_hash: str
    slack_webhook_url: Optional[str] = None
    created_at: datetime

class ProjectResponse(BaseModel):
    id: str
    name: str
    created_at: datetime
    slack_webhook_url: Optional[str] = None
