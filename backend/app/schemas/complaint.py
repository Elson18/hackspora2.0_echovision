from datetime import datetime
from typing import Annotated, List, Optional
from pydantic import BaseModel, Field, BeforeValidator

PyObjectId = Annotated[str, BeforeValidator(str)]

class LocationSchema(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    address: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    landmark: Optional[str] = None

class AttachmentSchema(BaseModel):
    file_url: str
    file_name: str
    file_type: str
    uploaded_by: PyObjectId
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

class StatusHistorySchema(BaseModel):
    status: str
    changed_by: PyObjectId
    note: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class FeedbackSchema(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None
    submitted_at: datetime = Field(default_factory=datetime.utcnow)

class ComplaintCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=150)
    description: str = Field(..., min_length=10)
    category: str = Field(..., pattern="^(ROAD|STREET_LIGHT|GARBAGE|DRAINAGE|WATER_SUPPLY|ELECTRICITY|TRAFFIC|PUBLIC_SAFETY|SANITATION|PARKS|PUBLIC_PROPERTY|OTHER)$")
    subcategory: Optional[str] = None
    location: LocationSchema
    landmark: Optional[str] = None
    urgency_level: Optional[str] = Field("MEDIUM", pattern="^(LOW|MEDIUM|HIGH|CRITICAL)$")

class ComplaintUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    priority: Optional[str] = Field(None, pattern="^(LOW|MEDIUM|HIGH|CRITICAL)$")
    severity: Optional[str] = Field(None, pattern="^(LOW|MEDIUM|HIGH|CRITICAL)$")
    status: Optional[str] = None
    department_id: Optional[PyObjectId] = None
    assigned_officer_id: Optional[PyObjectId] = None

class CommentCreate(BaseModel):
    comment: str = Field(..., min_length=1)

class CommentResponse(BaseModel):
    id: PyObjectId = Field(alias="_id")
    complaint_id: PyObjectId
    user_id: PyObjectId
    user_name: str
    user_role: str
    comment: str
    created_at: datetime

    class Config:
        populate_by_name = True

class ComplaintResponse(BaseModel):
    id: PyObjectId = Field(alias="_id")
    complaint_id: str
    citizen_id: PyObjectId
    title: str
    description: str
    original_language: str = "en"
    original_description: str = ""
    translated_description: Optional[str] = None
    ai_summary: Optional[str] = None
    category: str
    subcategory: Optional[str] = None
    severity: str
    priority: str
    status: str
    status_label: Optional[str] = None
    location: LocationSchema
    department_id: Optional[PyObjectId] = None
    assigned_officer_id: Optional[PyObjectId] = None
    attachments: List[AttachmentSchema] = []
    duplicate_of: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    assigned_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    resolution_notes: Optional[str] = None
    resolution_attachments: List[AttachmentSchema] = []
    citizen_feedback: Optional[FeedbackSchema] = None
    history: List[StatusHistorySchema] = []

    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }

class AssignComplaintRequest(BaseModel):
    department_id: PyObjectId
    officer_id: PyObjectId

class ResolveComplaintRequest(BaseModel):
    resolution_notes: str = Field(..., min_length=5)

class LinkDuplicateRequest(BaseModel):
    duplicate_of: str
