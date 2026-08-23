from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field

class UserDB(BaseModel):
    full_name: str
    email: EmailStr
    phone: str
    password_hash: str
    role: str = "CITIZEN"  # CITIZEN, OFFICER, ADMIN, SUPER_ADMIN
    profile_image: Optional[str] = None
    preferred_language: str = "en"
    address: Optional[str] = None
    department_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
