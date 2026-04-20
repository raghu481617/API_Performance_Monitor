from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ProjectMember(BaseModel):
    user_id: str
    role: str # "admin" | "member"
    email: Optional[str] = None # Added for UI convenience

class ProjectCreate(BaseModel):
    name: str
    slack_webhook_url: Optional[str] = None

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    slack_webhook_url: Optional[str] = None

class ProjectDocument(BaseModel):
    name: str
    owner_id: str
    members: List[ProjectMember] = []
    api_key_hash: str
    api_key_v2_hash: str
    slack_webhook_url: Optional[str] = None
    created_at: datetime

class ProjectResponse(BaseModel):
    id: str
    name: str
    owner_id: str
    role: Optional[str] = "owner" # User's role in this project
    created_at: datetime
    slack_webhook_url: Optional[str] = None
    members_count: Optional[int] = 0
