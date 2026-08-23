from fastapi import APIRouter, Depends, status
from core.database import get_db
from core.security import get_current_user
from repositories.complaint_repository import ComplaintRepository
from repositories.user_repository import UserRepository
from services.complaint_service import ComplaintService
from services.duplicate_service import DuplicateService
from services.notification_service import NotificationService
from repositories.notification_repository import NotificationRepository
from schemas.feedback import FeedbackCreate
from schemas.complaint import ComplaintResponse

router = APIRouter(prefix="/complaints", tags=["Citizen Feedback"])

def get_complaint_service(db=Depends(get_db)) -> ComplaintService:
    complaint_repo = ComplaintRepository(db)
    user_repo = UserRepository(db)
    dup_service = DuplicateService(complaint_repo)
    notif_service = NotificationService(NotificationRepository(db))
    return ComplaintService(complaint_repo, user_repo, dup_service, notif_service)

@router.post("/{complaint_id}/feedback", response_model=dict)
async def submit_feedback(
    complaint_id: str,
    payload: FeedbackCreate,
    current_user: dict = Depends(get_current_user),
    service: ComplaintService = Depends(get_complaint_service)
):
    citizen_id = str(current_user["_id"])
    updated = await service.submit_feedback(
        complaint_id=complaint_id,
        citizen_id=citizen_id,
        rating=payload.rating,
        comment=payload.comment
    )
    return {
        "success": True,
        "data": ComplaintResponse.model_validate(updated).model_dump(by_alias=True)
    }
