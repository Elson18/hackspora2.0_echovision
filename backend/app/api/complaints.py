from fastapi import APIRouter, Depends, status, Query, UploadFile, File
from typing import List, Optional
from core.database import get_db
from core.security import get_current_user, RoleChecker
from core.exceptions import PortalException
from repositories.complaint_repository import ComplaintRepository
from repositories.user_repository import UserRepository
from repositories.notification_repository import NotificationRepository
from services.complaint_service import ComplaintService
from services.duplicate_service import DuplicateService
from services.notification_service import NotificationService
from schemas.complaint import (
    ComplaintCreate, ComplaintUpdate, ComplaintResponse, 
    CommentCreate, CommentResponse, AssignComplaintRequest, 
    ResolveComplaintRequest, LinkDuplicateRequest
)
from datetime import datetime

router = APIRouter(prefix="/complaints", tags=["Complaint Management"])

def get_complaint_repo(db=Depends(get_db)) -> ComplaintRepository:
    return ComplaintRepository(db)

def get_user_repo(db=Depends(get_db)) -> UserRepository:
    return UserRepository(db)

def get_complaint_service(db=Depends(get_db)) -> ComplaintService:
    complaint_repo = ComplaintRepository(db)
    user_repo = UserRepository(db)
    dup_service = DuplicateService(complaint_repo)
    notif_service = NotificationService(NotificationRepository(db))
    return ComplaintService(complaint_repo, user_repo, dup_service, notif_service)

def serialize_complaint(item, pref_lang: str) -> dict:
    from core.i18n import translate
    data = ComplaintResponse.model_validate(item).model_dump(by_alias=True)
    data["status_label"] = translate(data["status"], lang=pref_lang)
    return data

# 1. MAP API (Registered first to avoid path collision)
@router.get("/map", response_model=dict)
async def get_map_complaints(
    current_user: dict = Depends(get_current_user),
    repo: ComplaintRepository = Depends(get_complaint_repo)
):
    # Retrieve lightweight list for map view (no citizen sensitive data)
    data = await repo.list_for_map()
    return {
        "success": True,
        "data": data
    }

# 2. MY COMPLAINTS (Registered before ID lookup to avoid conflict)
@router.get("/my", response_model=dict)
async def get_my_complaints(
    limit: int = Query(50, ge=1, le=100),
    skip: int = Query(0, ge=0),
    current_user: dict = Depends(get_current_user),
    repo: ComplaintRepository = Depends(get_complaint_repo)
):
    user_id = str(current_user["_id"])
    role = current_user["role"]
    
    if role == "CITIZEN":
        items = await repo.list_citizen_complaints(user_id, limit, skip)
    elif role == "OFFICER":
        items = await repo.list_officer_complaints(user_id, limit, skip)
    else: # Admins can see all
        items = await repo.list_filtered(limit=limit, skip=skip)
        
    pref_lang = current_user.get("preferred_language", "en")
    serialized = [serialize_complaint(item, pref_lang) for item in items]
    return {
        "success": True,
        "data": serialized
    }

# 3. CREATE COMPLAINT
@router.post("", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_complaint(
    payload: ComplaintCreate,
    current_user: dict = Depends(get_current_user),
    service: ComplaintService = Depends(get_complaint_service)
):
    if current_user["role"] != "CITIZEN":
        raise PortalException(code="FORBIDDEN", message="Only citizens can submit complaints directly", status_code=403)
        
    citizen_id = str(current_user["_id"])
    complaint = await service.create_complaint(payload, citizen_id)
    pref_lang = current_user.get("preferred_language", "en")
    return {
        "success": True,
        "data": serialize_complaint(complaint, pref_lang)
    }

# 4. GET COMPLAINT DETAILS
@router.get("/{complaint_id}", response_model=dict)
async def get_complaint_details(
    complaint_id: str,
    current_user: dict = Depends(get_current_user),
    repo: ComplaintRepository = Depends(get_complaint_repo)
):
    complaint = await repo.get_by_id(complaint_id)
    if not complaint:
        raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
        
    # Check permissions (Citizen can only view their own)
    user_role = current_user["role"]
    user_id = str(current_user["_id"])
    if user_role == "CITIZEN" and complaint["citizen_id"] != user_id:
        raise PortalException(code="FORBIDDEN", message="Access denied", status_code=403)
        
    pref_lang = current_user.get("preferred_language", "en")
    return {
        "success": True,
        "data": serialize_complaint(complaint, pref_lang)
    }

# 5. ASSIGN COMPLAINT (Admin only)
@router.post("/{complaint_id}/assign", response_model=dict)
async def assign_complaint(
    complaint_id: str,
    payload: AssignComplaintRequest,
    current_user: dict = Depends(RoleChecker(["ADMIN", "SUPER_ADMIN"])),
    service: ComplaintService = Depends(get_complaint_service)
):
    admin_id = str(current_user["_id"])
    updated = await service.assign_complaint(
        complaint_id=complaint_id,
        department_id=payload.department_id,
        officer_id=payload.officer_id,
        admin_id=admin_id
    )
    return {
        "success": True,
        "data": ComplaintResponse.model_validate(updated).model_dump(by_alias=True)
    }

# 6. RESOLVE COMPLAINT (Officer only)
@router.post("/{complaint_id}/resolve", response_model=dict)
async def resolve_complaint(
    complaint_id: str,
    payload: ResolveComplaintRequest,
    current_user: dict = Depends(RoleChecker(["OFFICER"])),
    service: ComplaintService = Depends(get_complaint_service)
):
    officer_id = str(current_user["_id"])
    
    # We support an optional file upload for verification, initially empty
    updated = await service.resolve_complaint(
        complaint_id=complaint_id,
        officer_id=officer_id,
        resolution_notes=payload.resolution_notes,
        resolution_attachments=[]
    )
    return {
        "success": True,
        "data": ComplaintResponse.model_validate(updated).model_dump(by_alias=True)
    }

# 7. REOPEN COMPLAINT
@router.post("/{complaint_id}/reopen", response_model=dict)
async def reopen_complaint(
    complaint_id: str,
    reason: str = Query(..., min_length=5),
    current_user: dict = Depends(get_current_user),
    service: ComplaintService = Depends(get_complaint_service)
):
    citizen_id = str(current_user["_id"])
    updated = await service.reopen_complaint(
        complaint_id=complaint_id,
        citizen_id=citizen_id,
        reason=reason
    )
    return {
        "success": True,
        "data": ComplaintResponse.model_validate(updated).model_dump(by_alias=True)
    }

# 8. UPDATE COMPLAINT (Admin / Officer for status updates)
@router.patch("/{complaint_id}", response_model=dict)
async def update_complaint(
    complaint_id: str,
    payload: ComplaintUpdate,
    current_user: dict = Depends(get_current_user),
    repo: ComplaintRepository = Depends(get_complaint_repo)
):
    complaint = await repo.get_by_id(complaint_id)
    if not complaint:
        raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
        
    user_role = current_user["role"]
    user_id = str(current_user["_id"])
    
    # Citizens cannot edit complaints after submission
    if user_role == "CITIZEN":
        raise PortalException(code="FORBIDDEN", message="Citizens cannot update complaints directly", status_code=403)
        
    # Officers can only update the status of assigned complaints to IN_PROGRESS
    if user_role == "OFFICER":
        if complaint.get("assigned_officer_id") != user_id:
            raise PortalException(code="FORBIDDEN", message="You are not assigned to this complaint", status_code=403)
        # Limit officer fields
        if payload.status not in ["IN_PROGRESS"]:
            raise PortalException(code="FORBIDDEN", message="Officers can only transition status to IN_PROGRESS via PATCH, use /resolve for resolution", status_code=400)
        update_data = {"status": payload.status}
    else:
        # Admins have full access to change status, department, officer, category, priority
        update_data = payload.model_dump(exclude_unset=True)
        
    updated = await repo.update(
        identifier=complaint_id,
        update_data=update_data,
        changer_id=user_id,
        note=f"Complaint updated fields: {', '.join(update_data.keys())}"
    )
    return {
        "success": True,
        "data": ComplaintResponse.model_validate(updated).model_dump(by_alias=True)
    }

# 9. DELETE COMPLAINT (Admin only)
@router.delete("/{complaint_id}", response_model=dict)
async def delete_complaint(
    complaint_id: str,
    current_user: dict = Depends(RoleChecker(["ADMIN", "SUPER_ADMIN"])),
    repo: ComplaintRepository = Depends(get_complaint_repo)
):
    res = await repo.collection.delete_one({"complaint_id": complaint_id})
    if res.deleted_count == 0:
        raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
    return {
        "success": True,
        "data": {"message": "Complaint deleted successfully"}
    }

# 10. TRACKING / HISTORY
@router.get("/{complaint_id}/tracking", response_model=dict)
async def track_complaint(
    complaint_id: str,
    current_user: dict = Depends(get_current_user),
    repo: ComplaintRepository = Depends(get_complaint_repo)
):
    complaint = await repo.get_by_id(complaint_id)
    if not complaint:
        raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
        
    return {
        "success": True,
        "data": {
            "complaint_id": complaint["complaint_id"],
            "status": complaint["status"],
            "category": complaint["category"],
            "priority": complaint["priority"],
            "created_at": complaint["created_at"].isoformat(),
            "updated_at": complaint["updated_at"].isoformat()
        }
    }

@router.get("/{complaint_id}/history", response_model=dict)
async def get_complaint_history(
    complaint_id: str,
    current_user: dict = Depends(get_current_user),
    repo: ComplaintRepository = Depends(get_complaint_repo)
):
    complaint = await repo.get_by_id(complaint_id)
    if not complaint:
        raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
        
    # Serialize history
    history = []
    for h in complaint.get("history", []):
        history.append({
            "status": h["status"],
            "changed_by": str(h["changed_by"]),
            "note": h.get("note"),
            "timestamp": h["timestamp"].isoformat()
        })
    return {
        "success": True,
        "data": history
    }

# 11. COMMENTS
@router.post("/{complaint_id}/comments", response_model=dict)
async def add_comment(
    complaint_id: str,
    payload: CommentCreate,
    current_user: dict = Depends(get_current_user),
    repo: ComplaintRepository = Depends(get_complaint_repo)
):
    complaint = await repo.get_by_id(complaint_id)
    if not complaint:
        raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
        
    # Citizen can only comment on their own complaint
    user_id = str(current_user["_id"])
    if current_user["role"] == "CITIZEN" and complaint["citizen_id"] != user_id:
        raise PortalException(code="FORBIDDEN", message="Access denied", status_code=403)
        
    comment = await repo.add_comment(
        complaint_id_str=str(complaint["_id"]),
        user_id=user_id,
        user_name=current_user["full_name"],
        user_role=current_user["role"],
        text=payload.comment
    )
    
    return {
        "success": True,
        "data": CommentResponse.model_validate(comment).model_dump(by_alias=True)
    }

@router.get("/{complaint_id}/comments", response_model=dict)
async def list_comments(
    complaint_id: str,
    current_user: dict = Depends(get_current_user),
    repo: ComplaintRepository = Depends(get_complaint_repo)
):
    complaint = await repo.get_by_id(complaint_id)
    if not complaint:
        raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
        
    # Citizen can only read comments on their own complaint
    user_id = str(current_user["_id"])
    if current_user["role"] == "CITIZEN" and complaint["citizen_id"] != user_id:
        raise PortalException(code="FORBIDDEN", message="Access denied", status_code=403)
        
    comments = await repo.list_comments(str(complaint["_id"]))
    serialized = [CommentResponse.model_validate(c).model_dump(by_alias=True) for c in comments]
    return {
        "success": True,
        "data": serialized
    }

# 12. IMAGE / EVIDENCE UPLOAD
# Direct file uploads mapping to local mock file server to return external file_url
@router.post("/{complaint_id}/attachments", response_model=dict)
async def upload_attachment(
    complaint_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    repo: ComplaintRepository = Depends(get_complaint_repo)
):
    from utils.validators import validate_uploaded_file, validate_attachments_count
    import os
    import shutil
    
    complaint = await repo.get_by_id(complaint_id)
    if not complaint:
        raise PortalException(code="COMPLAINT_NOT_FOUND", message="Complaint not found", status_code=404)
        
    # Citizen can only upload to their own complaint
    user_id = str(current_user["_id"])
    if current_user["role"] == "CITIZEN" and complaint["citizen_id"] != user_id:
        raise PortalException(code="FORBIDDEN", message="Access denied", status_code=403)
        
    validate_uploaded_file(file)
    validate_attachments_count(len(complaint.get("attachments", [])), 1)
    
    # Save file locally in the uploads folder and construct a mock URL
    # (avoiding exposing local filesystem path directly)
    uploads_dir = os.path.join("d:\\hackspora\\hackspora2.0_echovision\\backend", "uploads")
    os.makedirs(uploads_dir, exist_ok=True)
    
    file_uuid = str(uuid.uuid4())
    ext = file.filename.split(".")[-1]
    safe_filename = f"{file_uuid}.{ext}"
    dest_path = os.path.join(uploads_dir, safe_filename)
    
    with open(dest_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Construct mock external URL
    # Can change to Cloudinary/S3 in production
    file_url = f"http://localhost:8000/uploads/{safe_filename}"
    
    new_attachment = {
        "file_url": file_url,
        "file_name": file.filename,
        "file_type": file.content_type,
        "uploaded_by": user_id,
        "uploaded_at": datetime.utcnow()
    }
    
    updated = await repo.collection.find_one_and_update(
        {"complaint_id": complaint["complaint_id"]},
        {"$push": {"attachments": new_attachment}, "$set": {"updated_at": datetime.utcnow()}},
        return_document=True
    )
    
    return {
        "success": True,
        "data": ComplaintResponse.model_validate(updated).model_dump(by_alias=True)
    }

import uuid
