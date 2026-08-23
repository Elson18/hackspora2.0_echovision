from typing import Optional
from pydantic import BaseModel, Field

class ChatbotRequest(BaseModel):
    session_id: Optional[str] = None
    message: str = Field(..., min_length=1)
    language: str = Field("en", pattern="^(en|ta|hi|te|kn|ml)$")

class ChatbotResponse(BaseModel):
    session_id: str
    message: str
    intent: str
    next_step: Optional[str] = None
    language: str = "en"
    detected_language: str = "en"
