from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class EventCreate(BaseModel):
    method: str
    endpoint: str
    status_code: int
    response_time_ms: float
    error_message: Optional[str] = None
    tags: Optional[Dict[str, Any]] = Field(default_factory=dict)

class EventDocument(BaseModel):
    project_id: str
    method: str
    endpoint: str
    status_code: int
    response_time_ms: float
    timestamp: datetime
    error_message: Optional[str] = None
    tags: Dict[str, Any]

class EventResponse(BaseModel):
    id: str
    method: str
    endpoint: str
    status_code: int
    response_time_ms: float
    timestamp: datetime
    error_message: Optional[str] = None
    tags: Dict[str, Any]

class PaginatedEventResponse(BaseModel):
    events: List[EventResponse]
    total: int
    page: int
    pages: int
