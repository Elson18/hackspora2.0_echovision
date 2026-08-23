from fastapi import APIRouter, Depends, status
from core.database import get_db
from core.security import get_current_user
from repositories.notification_repository import NotificationRepository

router = APIRouter(prefix="/notifications", tags=["Notifications"])

def get_notif_repo(db=Depends(get_db)) -> NotificationRepository:
    return NotificationRepository(db)

@router.get("", response_model=dict)
async def list_notifications(
    current_user: dict = Depends(get_current_user),
    repo: NotificationRepository = Depends(get_notif_repo)
):
    user_id = str(current_user["_id"])
    from core.i18n import translate
    notifications = await repo.list_for_user(user_id)
    pref_lang = current_user.get("preferred_language", "en")
    
    # Simple serialization of MongoDB documents
    serialized = []
    for n in notifications:
        title = n["title"]
        message = n["message"]
        
        title_key = n.get("title_key")
        message_key = n.get("message_key")
        template_args = n.get("template_args") or {}
        
        if title_key:
            trans_title = translate(title_key, lang=pref_lang, **template_args)
            if trans_title != title_key:
                title = trans_title
                
        if message_key:
            trans_msg = translate(message_key, lang=pref_lang, **template_args)
            if trans_msg != message_key:
                message = trans_msg

        serialized.append({
            "_id": str(n["_id"]),
            "user_id": str(n["user_id"]),
            "complaint_id": n.get("complaint_id"),
            "title": title,
            "message": message,
            "is_read": n["is_read"],
            "created_at": n["created_at"].isoformat()
        })
        
    return {
        "success": True,
        "data": serialized
    }

@router.patch("/{id}/read", response_model=dict)
async def mark_as_read(
    id: str,
    current_user: dict = Depends(get_current_user),
    repo: NotificationRepository = Depends(get_notif_repo)
):
    from core.exceptions import PortalException
    user_id = str(current_user["_id"])
    success = await repo.mark_as_read(id, user_id)
    if not success:
        raise PortalException(
            code="NOTIFICATION_NOT_FOUND",
            message="Notification not found or access denied",
            status_code=status.HTTP_404_NOT_FOUND
        )
    return {
        "success": True,
        "data": {"message": "Notification marked as read"}
    }
