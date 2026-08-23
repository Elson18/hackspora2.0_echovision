from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from services.location_service import location_service
from core.security import get_current_user

router = APIRouter(prefix="/location", tags=["Location Geocoding"])

class GeocodeRequest(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)

@router.post("/reverse-geocode", response_model=dict)
async def reverse_geocode(
    payload: GeocodeRequest,
    current_user: dict = Depends(get_current_user)
):
    details = await location_service.reverse_geocode(payload.latitude, payload.longitude)
    return {
        "success": True,
        "data": details
    }
