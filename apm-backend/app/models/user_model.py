from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    name: str
    email: str
    password: str


class UserDocument(BaseModel):
    name: str
    email: str
    password_hash: str
    created_at: datetime


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    created_at: datetime
