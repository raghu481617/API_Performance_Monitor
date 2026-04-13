from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

class MetricsResponse(BaseModel):
    total: int
    errors: int
    error_rate: float
    avg_ms: float
    p50: float
    p95: float
    p99: float

class TimeSeriesPoint(BaseModel):
    time: datetime
    requests: int
    errors: int
    p50: float
    p95: float
    p99: float

class EndpointStats(BaseModel):
    endpoint: str
    requests: int
    error_rate: float
    avg_ms: float
    p99: float

class StatusCodeStats(BaseModel):
    headers: Dict[str, int] # e.g. {"2xx": 100, "3xx": 5...}
