from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class FeedbackDB(BaseModel):
    complaint_id: str
    citizen_id: str
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
