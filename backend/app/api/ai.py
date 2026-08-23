from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from services.ai_service import ai_service
from core.security import get_current_user

router = APIRouter(prefix="/ai", tags=["AI Operations"])

class AnalyzeRequest(BaseModel):
    description: str = Field(..., min_length=10)

@router.post("/analyze-complaint", response_model=dict)
async def analyze_complaint(
    payload: AnalyzeRequest,
    current_user: dict = Depends(get_current_user)
):
    analysis = await ai_service.analyze_complaint(payload.description)
    return {
        "success": True,
        "data": analysis
    }
