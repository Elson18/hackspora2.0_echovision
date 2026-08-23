from typing import Dict, List, Optional
from pydantic import BaseModel

class DashboardMetrics(BaseModel):
    total_complaints: int
    submitted: int
    under_review: int
    in_progress: int
    resolved: int
    critical: int
    average_resolution_time_hours: float

class CategoryAnalytic(BaseModel):
    category: str
    count: int
    resolved: int

class StatusAnalytic(BaseModel):
    status: str
    count: int

class DepartmentAnalytic(BaseModel):
    department_name: str
    count: int
    resolved: int

class LocationAnalytic(BaseModel):
    city: str
    district: str
    count: int

class TrendAnalytic(BaseModel):
    date: str
    count: int
