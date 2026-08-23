from datetime import datetime
from pydantic import BaseModel, Field

class PasswordResetTokenDB(BaseModel):
    user_id: str
    token_hash: str
    expires_at: datetime
    used: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
