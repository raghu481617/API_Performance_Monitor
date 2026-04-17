from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

class AlertBase(BaseModel):
    type: str # "error_rate" | "latency"
    threshold: float
    window: str # "1m", "5m", "15m", "1h"
    enabled: bool = True

class AlertCreate(AlertBase):
    pass

class AlertUpdate(BaseModel):
    type: Optional[str] = None
    threshold: Optional[float] = None
    window: Optional[str] = None
    enabled: Optional[bool] = None

class AlertDocument(AlertBase):
    project_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class AlertResponse(AlertBase):
    id: str
    project_id: str
    created_at: datetime

    class Config:
        from_attributes = True
        json_encoders = {ObjectId: str}
