from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class InviteCreate(BaseModel):
    email: EmailStr
    role: str = "member" # "admin" | "member"

class InviteDocument(BaseModel):
    email: str
    project_id: str
    project_name: str
    invited_by: str # User ID
    role: str
    token: str
    status: str = "pending" # "pending" | "accepted" | "expired"
    created_at: datetime
    expires_at: datetime

class InviteResponse(BaseModel):
    id: str
    email: str
    project_name: str
    role: str
    status: str
    created_at: datetime
