from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class NotificationDB(BaseModel):
    user_id: str
    complaint_id: Optional[str] = None
    title: str
    message: str
    title_key: Optional[str] = None
    message_key: Optional[str] = None
    template_args: Optional[dict] = None
    is_read: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
