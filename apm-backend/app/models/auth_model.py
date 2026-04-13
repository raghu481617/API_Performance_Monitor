from pydantic import BaseModel
from datetime import datetime

class RefreshTokenDocument(BaseModel):
    user_id: str
    refresh_token_hash: str
    expires_at: datetime
    created_at: datetime
    is_revoked: bool = False
