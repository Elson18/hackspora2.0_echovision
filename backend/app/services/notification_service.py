import logging
from typing import Optional
from models.notification import NotificationDB
from repositories.notification_repository import NotificationRepository

logger = logging.getLogger(__name__)

class BaseNotificationProvider:
    async def send(self, user_id: str, title: str, message: str, complaint_id: Optional[str] = None, title_key: Optional[str] = None, message_key: Optional[str] = None, template_args: Optional[dict] = None):
        raise NotImplementedError()

class InAppNotificationProvider(BaseNotificationProvider):
    def __init__(self, notif_repo: NotificationRepository):
        self.notif_repo = notif_repo

    async def send(self, user_id: str, title: str, message: str, complaint_id: Optional[str] = None, title_key: Optional[str] = None, message_key: Optional[str] = None, template_args: Optional[dict] = None):
        notif_db = NotificationDB(
            user_id=user_id,
            complaint_id=complaint_id,
            title=title,
            message=message,
            title_key=title_key,
            message_key=message_key,
            template_args=template_args
        )
        await self.notif_repo.create(notif_db)
        logger.info(f"Sent in-app notification to user {user_id}: {title}")

# Extensible placeholders for future provider additions
class EmailNotificationProvider(BaseNotificationProvider):
    async def send(self, user_id: str, title: str, message: str, complaint_id: Optional[str] = None, title_key: Optional[str] = None, message_key: Optional[str] = None, template_args: Optional[dict] = None):
        # Placeholder for SMTP/SendGrid integration
        logger.info(f"[Email Channel Stub] Send email to {user_id} - {title}")

class SMSNotificationProvider(BaseNotificationProvider):
    async def send(self, user_id: str, title: str, message: str, complaint_id: Optional[str] = None, title_key: Optional[str] = None, message_key: Optional[str] = None, template_args: Optional[dict] = None):
        # Placeholder for Twilio SMS integration
        logger.info(f"[SMS Channel Stub] Send SMS to {user_id} - {title}")


class NotificationService:
    def __init__(self, notif_repo: NotificationRepository):
        self.providers = [
            InAppNotificationProvider(notif_repo),
            EmailNotificationProvider(),
            SMSNotificationProvider()
        ]

    async def send_notification(self, user_id: str, title: str, message: str, complaint_id: Optional[str] = None, title_key: Optional[str] = None, message_key: Optional[str] = None, template_args: Optional[dict] = None):
        for provider in self.providers:
            try:
                await provider.send(
                    user_id=user_id,
                    title=title,
                    message=message,
                    complaint_id=complaint_id,
                    title_key=title_key,
                    message_key=message_key,
                    template_args=template_args
                )
            except Exception as e:
                logger.error(f"Failed to send notification via provider {provider.__class__.__name__}: {e}")

    # Specific event triggers
    async def notify_complaint_submitted(self, citizen_id: str, complaint_id: str):
        title = "Complaint Submitted"
        message = f"Your complaint {complaint_id} has been successfully submitted and is under review."
        await self.send_notification(citizen_id, title, message, complaint_id, title_key="COMPLAINT_SUBMITTED_TITLE", message_key="COMPLAINT_SUBMITTED_MSG", template_args={"complaint_id": complaint_id})

    async def notify_complaint_verified(self, citizen_id: str, complaint_id: str):
        title = "Complaint Verified"
        message = f"Your complaint {complaint_id} has been verified by our team."
        await self.send_notification(citizen_id, title, message, complaint_id, title_key="COMPLAINT_VERIFIED_TITLE", message_key="COMPLAINT_VERIFIED_MSG", template_args={"complaint_id": complaint_id})

    async def notify_complaint_assigned(self, citizen_id: str, officer_id: str, complaint_id: str):
        # Notify citizen
        title_citizen = "Complaint Assigned"
        message_citizen = f"Your complaint {complaint_id} has been assigned to an officer."
        await self.send_notification(citizen_id, title_citizen, message_citizen, complaint_id, title_key="COMPLAINT_ASSIGNED_TITLE", message_key="COMPLAINT_ASSIGNED_MSG", template_args={"complaint_id": complaint_id})
        
        # Notify officer
        title_officer = "New Complaint Assigned"
        message_officer = f"You have been assigned a new complaint {complaint_id} for resolution."
        await self.send_notification(officer_id, title_officer, message_officer, complaint_id, title_key="OFFICER_ASSIGNED_TITLE", message_key="OFFICER_ASSIGNED_MSG", template_args={"complaint_id": complaint_id})

    async def notify_status_changed(self, citizen_id: str, status: str, complaint_id: str):
        title = "Complaint Status Updated"
        message = f"Your complaint {complaint_id} status has changed to: {status}."
        await self.send_notification(citizen_id, title, message, complaint_id, title_key="STATUS_UPDATED_TITLE", message_key="STATUS_UPDATED_MSG", template_args={"complaint_id": complaint_id, "status": status})

    async def notify_complaint_resolved(self, citizen_id: str, complaint_id: str):
        title = "Complaint Resolved"
        message = f"Your complaint {complaint_id} has been marked as RESOLVED. Please provide your feedback."
        await self.send_notification(citizen_id, title, message, complaint_id, title_key="COMPLAINT_RESOLVED_TITLE", message_key="COMPLAINT_RESOLVED_MSG", template_args={"complaint_id": complaint_id})

    async def notify_complaint_reopened(self, officer_id: Optional[str], admin_id: Optional[str], complaint_id: str):
        # Notify officer if assigned
        if officer_id:
            title = "Complaint Reopened"
            message = f"Complaint {complaint_id} has been reopened by the citizen."
            await self.send_notification(officer_id, title, message, complaint_id, title_key="COMPLAINT_REOPENED_TITLE", message_key="COMPLAINT_REOPENED_MSG", template_args={"complaint_id": complaint_id})

    async def notify_admin_message(self, user_id: str, complaint_id: str, message_text: str):
        title = "Message from Administrator"
        message = f"Regarding complaint {complaint_id}: {message_text}"
        await self.send_notification(user_id, title, message, complaint_id, title_key="ADMIN_MESSAGE_TITLE", message_key="ADMIN_MESSAGE_MSG", template_args={"complaint_id": complaint_id, "message_text": message_text})
