from bson import ObjectId
from datetime import datetime
from typing import List, Optional
from fastapi import status
from core.exceptions import PortalException
from models.complaint import ComplaintDB, LocationDetails, GeoJSONPoint, DBAttachment, DBFeedback
from repositories.complaint_repository import ComplaintRepository
from repositories.user_repository import UserRepository
from services.duplicate_service import DuplicateService
from services.notification_service import NotificationService
from schemas.complaint import ComplaintCreate, FeedbackSchema

class ComplaintService:
    def __init__(
        self,
        complaint_repo: ComplaintRepository,
        user_repo: UserRepository,
        dup_service: DuplicateService,
        notif_service: NotificationService
    ):
        self.complaint_repo = complaint_repo
        self.user_repo = user_repo
        self.dup_service = dup_service
        self.notif_service = notif_service

    async def create_complaint(self, complaint_in: ComplaintCreate, citizen_id: str) -> dict:
        # Generate complaint ID
        from utils.complaint_id import generate_complaint_id
        complaint_id = await generate_complaint_id(self.complaint_repo.db)
        
        # Geocode the address details using location_service
        from services.location_service import location_service
        loc_info = await location_service.reverse_geocode(
            complaint_in.location.latitude,
            complaint_in.location.longitude
        )
        
        # Override address details from input if provided
        for key in ["address", "city", "district", "state", "pincode", "landmark"]:
            val = getattr(complaint_in.location, key, None)
            if val:
                loc_info[key] = val

        loc_details = LocationDetails(
            latitude=loc_info["latitude"],
            longitude=loc_info["longitude"],
            address=loc_info["address"],
            city=loc_info["city"],
            district=loc_info["district"],
            state=loc_info["state"],
            pincode=loc_info["pincode"],
            landmark=loc_info.get("landmark")
        )
        
        # Create GeoJSON point
        location_geom = GeoJSONPoint(
            coordinates=[loc_info["longitude"], loc_info["latitude"]]
        )
        
        # Call AI analyzer to extract summary, keywords, and priority metrics
        from services.ai_service import ai_service
        ai_analysis = await ai_service.analyze_complaint(complaint_in.description)
        
        # Determine initial priority
        # Urgency is determined using citizen provided urgency + AI recommendations
        # Note: Admin can override priority later
        priority = complaint_in.urgency_level or ai_analysis["severity"]
        
        complaint_db = ComplaintDB(
            complaint_id=complaint_id,
            citizen_id=citizen_id,
            title=complaint_in.title,
            description=complaint_in.description,
            ai_summary=ai_analysis["summary"],
            category=complaint_in.category,
            subcategory=complaint_in.subcategory or ai_analysis["subcategory"],
            severity=ai_analysis["severity"],
            priority=priority,
            status="SUBMITTED",
            location=loc_details,
            location_geom=location_geom,
            history=[{
                "status": "SUBMITTED",
                "changed_by": citizen_id,
                "note": "Complaint created",
                "timestamp": datetime.utcnow()
            }]
        )
        
        # Check duplicate probability
        dup_check = await self.dup_service.detect_duplicate(
            longitude=loc_info["longitude"],
            latitude=loc_info["latitude"],
            category=complaint_in.category,
            description=complaint_in.description
        )
        
        if dup_check["is_duplicate"]:
            complaint_db.duplicate_of = dup_check["existing_complaint_id"]
            # Change status to UNDER_REVIEW to prompt admin merge/linking
            complaint_db.status = "UNDER_REVIEW"
            complaint_db.history.append({
                "status": "UNDER_REVIEW",
                "changed_by": citizen_id,
                "note": f"Possible duplicate of {dup_check['existing_complaint_id']} detected.",
                "timestamp": datetime.utcnow()
            })
            
        created = await self.complaint_repo.create(complaint_db)
        
        # Push notification
        await self.notif_service.notify_complaint_submitted(citizen_id, complaint_id)
        
        return created

    async def assign_complaint(self, complaint_id: str, department_id: str, officer_id: str, admin_id: str) -> dict:
        complaint = await self.complaint_repo.get_by_id(complaint_id)
        if not complaint:
            raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
            
        # Verify department exists
        from repositories.department_repository import DepartmentRepository
        dept_repo = DepartmentRepository(self.complaint_repo.db)
        dept = await dept_repo.get_by_id(department_id)
        if not dept:
            raise PortalException(code="DEPARTMENT_NOT_FOUND", message="Department not found", status_code=404)
            
        # Verify officer exists and belongs to the department
        officer = await self.user_repo.get_by_id(officer_id)
        if not officer or officer.get("role") != "OFFICER":
            raise PortalException(code="OFFICER_NOT_FOUND", message="Officer not found", status_code=404)
            
        if officer.get("department_id") and str(officer.get("department_id")) != str(department_id):
            raise PortalException(
                code="OFFICER_DEPARTMENT_MISMATCH",
                message="Officer does not belong to the selected department",
                status_code=400
            )
            
        update_data = {
            "department_id": str(department_id),
            "assigned_officer_id": str(officer_id),
            "status": "ASSIGNED",
            "assigned_at": datetime.utcnow()
        }
        
        updated = await self.complaint_repo.update(
            identifier=complaint_id,
            update_data=update_data,
            changer_id=admin_id,
            note=f"Assigned to department: {dept.get('name')} and officer: {officer.get('full_name')}"
        )
        
        # Trigger notifications
        await self.notif_service.notify_complaint_assigned(
            citizen_id=complaint["citizen_id"],
            officer_id=officer_id,
            complaint_id=complaint["complaint_id"]
        )
        
        return updated

    async def resolve_complaint(
        self,
        complaint_id: str,
        officer_id: str,
        resolution_notes: str,
        resolution_attachments: List[dict]
    ) -> dict:
        complaint = await self.complaint_repo.get_by_id(complaint_id)
        if not complaint:
            raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
            
        if complaint.get("assigned_officer_id") != officer_id:
            raise PortalException(
                code="FORBIDDEN",
                message="You are not the assigned officer for this complaint",
                status_code=status.HTTP_403_FORBIDDEN
            )
            
        update_data = {
            "status": "RESOLVED",
            "resolved_at": datetime.utcnow(),
            "resolution_notes": resolution_notes,
            "resolution_attachments": resolution_attachments
        }
        
        updated = await self.complaint_repo.update(
            identifier=complaint_id,
            update_data=update_data,
            changer_id=officer_id,
            note="Marked as resolved by officer"
        )
        
        # Trigger citizen notification
        await self.notif_service.notify_complaint_resolved(
            citizen_id=complaint["citizen_id"],
            complaint_id=complaint["complaint_id"]
        )
        
        return updated

    async def submit_feedback(self, complaint_id: str, citizen_id: str, rating: int, comment: Optional[str] = None) -> dict:
        complaint = await self.complaint_repo.get_by_id(complaint_id)
        if not complaint:
            raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
            
        if complaint.get("citizen_id") != citizen_id:
            raise PortalException(
                code="FORBIDDEN",
                message="You are not authorized to provide feedback for this complaint",
                status_code=403
            )
            
        if complaint.get("citizen_feedback"):
            raise PortalException(
                code="FEEDBACK_ALREADY_SUBMITTED",
                message="Feedback has already been submitted for this complaint",
                status_code=400
            )
            
        if complaint.get("status") != "RESOLVED":
            raise PortalException(
                code="COMPLAINT_NOT_RESOLVED",
                message="Feedback can only be provided for resolved complaints",
                status_code=400
            )
            
        feedback = DBFeedback(
            rating=rating,
            comment=comment,
            submitted_at=datetime.utcnow()
        )
        
        update_data = {
            "citizen_feedback": feedback.model_dump(),
            "status": "CLOSED" # Automatically close complaint when feedback is submitted
        }
        
        return await self.complaint_repo.update(
            identifier=complaint_id,
            update_data=update_data,
            changer_id=citizen_id,
            note="Feedback submitted by citizen, complaint closed"
        )

    async def reopen_complaint(self, complaint_id: str, citizen_id: str, reason: str) -> dict:
        complaint = await self.complaint_repo.get_by_id(complaint_id)
        if not complaint:
            raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
            
        if complaint.get("citizen_id") != citizen_id:
            raise PortalException(
                code="FORBIDDEN",
                message="You are not authorized to reopen this complaint",
                status_code=403
            )
            
        if complaint.get("status") not in ["RESOLVED", "CLOSED"]:
            raise PortalException(
                code="INVALID_STATUS_FOR_REOPEN",
                message="Only resolved or closed complaints can be reopened",
                status_code=400
            )
            
        update_data = {
            "status": "REOPENED",
            "citizen_feedback": None, # Clear prior feedback on reopen
            "resolved_at": None,
            "resolution_notes": None,
            "resolution_attachments": []
        }
        
        updated = await self.complaint_repo.update(
            identifier=complaint_id,
            update_data=update_data,
            changer_id=citizen_id,
            note=f"Reopened by citizen. Reason: {reason}"
        )
        
        # Trigger officer notification
        await self.notif_service.notify_complaint_reopened(
            officer_id=complaint.get("assigned_officer_id"),
            admin_id=None,
            complaint_id=complaint["complaint_id"]
        )
        
        return updated
