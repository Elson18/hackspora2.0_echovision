from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

class LocationDetails(BaseModel):
    latitude: float
    longitude: float
    address: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    landmark: Optional[str] = None

class GeoJSONPoint(BaseModel):
    type: str = "Point"
    coordinates: List[float]  # [longitude, latitude]

class DBAttachment(BaseModel):
    file_url: str
    file_name: str
    file_type: str
    uploaded_by: str  # User ID string
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

class DBStatusHistory(BaseModel):
    status: str
    changed_by: str  # User ID string
    note: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class DBFeedback(BaseModel):
    rating: int
    comment: Optional[str] = None
    submitted_at: datetime = Field(default_factory=datetime.utcnow)

class ComplaintDB(BaseModel):
    complaint_id: str
    citizen_id: str  # User ID string
    title: str
    description: str
    original_language: str = "en"
    original_description: str = ""
    translated_description: Optional[str] = None
    ai_summary: Optional[str] = None
    category: str
    subcategory: Optional[str] = None
    severity: str = "MEDIUM"  # LOW, MEDIUM, HIGH, CRITICAL
    priority: str = "MEDIUM"  # LOW, MEDIUM, HIGH, CRITICAL
    status: str = "SUBMITTED"
    location: LocationDetails
    location_geom: GeoJSONPoint  # For geospatial queries
    department_id: Optional[str] = None
    assigned_officer_id: Optional[str] = None
    attachments: List[DBAttachment] = []
    duplicate_of: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    assigned_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    resolution_notes: Optional[str] = None
    resolution_attachments: List[DBAttachment] = []
    citizen_feedback: Optional[DBFeedback] = None
    history: List[DBStatusHistory] = []
