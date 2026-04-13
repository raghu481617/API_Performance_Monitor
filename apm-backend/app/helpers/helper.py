from fastapi import HTTPException
from app.middleware.rate_limiter import check_rate_limit

async def check_rate_limit_wrapper(project_id: str, limit: int = 10000):
    """
    Wrapper for rate limiter to raise HTTPException 429.
    """
    is_allowed = await check_rate_limit(project_id, limit)
    if not is_allowed:
        raise HTTPException(
            status_code=429, 
            detail="Too many requests. Rate limit exceeded (10,000 req/min)."
        )

def validate_event(event_data: dict):
    """
    Validates basic event data requirements.
    """
    required_fields = ["method", "endpoint", "status_code", "response_time_ms"]
    for field in required_fields:
        if field not in event_data or event_data[field] is None:
            raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
    
    if not isinstance(event_data["status_code"], int):
        raise HTTPException(status_code=400, detail="status_code must be an integer")
    
    if event_data["response_time_ms"] <= 0:
        raise HTTPException(status_code=400, detail="response_time_ms must be greater than 0")
