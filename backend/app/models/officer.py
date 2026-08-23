from typing import Optional
from pydantic import BaseModel

class OfficerProfile(BaseModel):
    # Relates to the UserDB model where role == "OFFICER"
    user_id: str
    department_id: str
    is_available: bool = True
