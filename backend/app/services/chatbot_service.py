import re
import uuid
import logging
from datetime import datetime
from typing import Dict, Any, Tuple
from motor.motor_asyncio import AsyncIOMotorDatabase

from services.ai_service import ai_service
from services.location_service import location_service
from repositories.complaint_repository import ComplaintRepository
from models.complaint import ComplaintDB, LocationDetails, GeoJSONPoint
from bson import ObjectId

logger = logging.getLogger(__name__)

class ChatbotService:
    def __init__(self, db: AsyncIOMotorDatabase, complaint_repo: ComplaintRepository):
        self.sessions = db.chatbot_sessions
        self.complaint_repo = complaint_repo
        self.db = db

    async def get_or_create_session(self, session_id: str) -> Dict[str, Any]:
        if not session_id:
            session_id = str(uuid.uuid4())
            
        session = await self.sessions.find_one({"session_id": session_id})
        if not session:
            session = {
                "session_id": session_id,
                "state": "START",
                "intent": "GENERAL",
                "data": {},
                "updated_at": datetime.utcnow()
            }
            await self.sessions.insert_one(session)
        return session

    async def update_session(self, session_id: str, update_data: dict):
        update_data["updated_at"] = datetime.utcnow()
        await self.sessions.update_one({"session_id": session_id}, {"$set": update_data})

    async def delete_session(self, session_id: str):
        await self.sessions.delete_one({"session_id": session_id})

    async def process_message(self, session_id: str, message: str, citizen_id: str, language: str = "en") -> Tuple[str, str, str, str, str, str]:
        """
        Runs the translation wrapper and state machine on the user's message.
        Returns: (session_id, response_message, intent, next_step, active_language, detected_language)
        """
        detection = await ai_service.detect_language(message)
        detected_lang = detection["detected_language"]
        
        # Translate input to English for internal state machine processing
        message_en = message
        if detected_lang != "en":
            message_en = await ai_service.translate_text(message, "en")

        session_id, response_msg, intent, next_step = await self._process_message_internal(
            session_id=session_id,
            message=message_en,
            message_orig=message,
            detected_lang=detected_lang,
            citizen_id=citizen_id
        )

        # Translate output response back to user's preferred language (or detected language)
        target_lang = language or detected_lang
        if target_lang != "en" and response_msg:
            response_msg_translated = await ai_service.translate_text(response_msg, target_lang)
        else:
            response_msg_translated = response_msg

        return session_id, response_msg_translated, intent, next_step, target_lang, detected_lang

    async def _process_message_internal(self, session_id: str, message: str, message_orig: str, detected_lang: str, citizen_id: str) -> Tuple[str, str, str, str]:
        session = await self.get_or_create_session(session_id)
        current_state = session["state"]
        session_id = session["session_id"]
        intent = session["intent"]
        data = session["data"]

        message_clean = message.strip()
        message_lower = message_clean.lower()

        # Check for global override commands (e.g., cancel, reset)
        if any(w in message_lower for w in ["cancel complaint", "restart", "abort", "reset chatbot"]) and current_state != "START":
            await self.delete_session(session_id)
            return session_id, "I have cancelled your current flow. Let me know if you need anything else!", "CANCEL_COMPLAINT", "START"

        # Check for direct complaint ID tracking in any state
        complaint_id_match = re.search(r"CIV-\d{4}-\d{6}", message_clean, re.IGNORECASE)
        if complaint_id_match:
            cid = complaint_id_match.group(0).upper()
            tracking_msg = await self._track_complaint_by_id(cid)
            return session_id, tracking_msg, "TRACK_COMPLAINT", "START"

        # State machine processing
        if current_state == "START":
            # Detect intent (TRACK, CREATE, CANCEL, GENERAL)
            if any(w in message_lower for w in ["track", "status", "where is my", "check my"]):
                intent = "TRACK_COMPLAINT"
                await self.update_session(session_id, {"state": "TRACK_COMPLAINT", "intent": intent})
                return session_id, "Sure! Please provide your complaint ID (e.g. CIV-2026-000001).", intent, "TRACK_COMPLAINT"
            
            # Default to starting a complaint creation if they describe an issue
            intent = "CREATE_COMPLAINT"
            data["description"] = message_clean
            data["original_description"] = message_orig
            data["original_language"] = detected_lang
            data["translated_description"] = message_clean
            
            # Analyze description to pre-populate category/severity recommendations
            ai_recommendation = await ai_service.analyze_complaint(message_clean)
            data["category"] = ai_recommendation["category"]
            data["subcategory"] = ai_recommendation["subcategory"]
            data["severity"] = ai_recommendation["severity"]
            data["ai_summary"] = ai_recommendation["summary"]
            
            await self.update_session(session_id, {
                "state": "COLLECT_LOCATION",
                "intent": intent,
                "data": data
            })
            return (
                session_id,
                f"I can help you report a {data['category'].lower()} issue. Can you share the location? "
                "You can type your address or paste your latitude, longitude coordinates (e.g. 11.0168, 76.9558).",
                intent,
                "COLLECT_LOCATION"
            )

        elif current_state == "TRACK_COMPLAINT":
            # Try parsing a complaint ID from message
            if complaint_id_match:
                cid = complaint_id_match.group(0).upper()
                tracking_msg = await self._track_complaint_by_id(cid)
                await self.delete_session(session_id)
                return session_id, tracking_msg, "TRACK_COMPLAINT", "START"
            else:
                return session_id, "Please provide a valid complaint ID in the format: CIV-YYYY-NNNNNN.", "TRACK_COMPLAINT", "TRACK_COMPLAINT"

        elif current_state == "COLLECT_LOCATION":
            # Parse coordinates or address
            coords_match = re.findall(r"[-+]?\d*\.\d+|\d+", message_clean)
            parsed_loc = None
            if len(coords_match) >= 2:
                try:
                    lat, lng = float(coords_match[0]), float(coords_match[1])
                    parsed_loc = await location_service.reverse_geocode(lat, lng)
                except ValueError:
                    pass
            
            if not parsed_loc:
                # Treat the user's text as a direct address and mock lat/lng
                parsed_loc = {
                    "latitude": 11.0168,
                    "longitude": 76.9558,
                    "address": message_clean,
                    "city": "Coimbatore",
                    "district": "Coimbatore",
                    "state": "Tamil Nadu",
                    "pincode": "641001",
                    "landmark": ""
                }

            data["location"] = parsed_loc
            await self.update_session(session_id, {
                "state": "REQUEST_EVIDENCE",
                "data": data
            })
            return (
                session_id,
                "Do you have a photo or file evidence? If yes, please type the URL of the photo, or type 'no' to skip.",
                intent,
                "REQUEST_EVIDENCE"
            )

        elif current_state == "REQUEST_EVIDENCE":
            attachments = []
            if not any(w in message_lower for w in ["no", "none", "skip", "n"]):
                # Treat message as image url
                attachments.append({
                    "file_url": message_clean,
                    "file_name": "evidence.jpg",
                    "file_type": "image/jpeg",
                    "uploaded_by": citizen_id
                })
            
            data["attachments"] = attachments
            await self.update_session(session_id, {
                "state": "USER_CONFIRMATION",
                "data": data
            })
            
            loc = data["location"]
            preview = (
                f"**Complaint Summary Preview**:\n"
                f"📝 **Description**: {data['description']}\n"
                f"🏷️ **Category**: {data['category']} ({data.get('subcategory', 'GENERAL')})\n"
                f"📍 **Address**: {loc.get('address')}\n"
                f"🚨 **Severity**: {data.get('severity', 'MEDIUM')}\n"
                f"📎 **Evidence**: {'Provided' if attachments else 'None'}\n\n"
                f"Would you like to submit this complaint? Type **yes** to confirm, or **cancel** to discard."
            )
            return session_id, preview, intent, "USER_CONFIRMATION"

        elif current_state == "USER_CONFIRMATION":
            if any(w in message_lower for w in ["yes", "confirm", "y"]):
                # Submit complaint
                from utils.complaint_id import generate_complaint_id
                complaint_id = await generate_complaint_id(self.db)
                
                loc_dict = data["location"]
                loc_details = LocationDetails(
                    latitude=loc_dict["latitude"],
                    longitude=loc_dict["longitude"],
                    address=loc_dict["address"],
                    city=loc_dict["city"],
                    district=loc_dict["district"],
                    state=loc_dict["state"],
                    pincode=loc_dict["pincode"],
                    landmark=loc_dict.get("landmark")
                )
                
                geojson = GeoJSONPoint(coordinates=[loc_dict["longitude"], loc_dict["latitude"]])
                
                complaint_db = ComplaintDB(
                    complaint_id=complaint_id,
                    citizen_id=citizen_id,
                    title=data.get("ai_summary") or f"Issue reporting {data['category'].lower()}",
                    description=data["description"],
                    original_language=data.get("original_language", "en"),
                    original_description=data.get("original_description", data["description"]),
                    translated_description=data.get("translated_description", data["description"]),
                    ai_summary=data.get("ai_summary"),
                    category=data["category"],
                    subcategory=data.get("subcategory"),
                    severity=data.get("severity", "MEDIUM"),
                    priority=data.get("severity", "MEDIUM"),
                    status="SUBMITTED",
                    location=loc_details,
                    location_geom=geojson,
                    attachments=data.get("attachments", []),
                    history=[{
                        "status": "SUBMITTED",
                        "changed_by": citizen_id,
                        "note": "Complaint submitted via Chatbot",
                        "timestamp": datetime.utcnow()
                    }]
                )
                
                # Check for duplicates before creation
                from services.duplicate_service import DuplicateService
                dup_service = DuplicateService(self.complaint_repo)
                dup_check = await dup_service.detect_duplicate(
                    longitude=loc_dict["longitude"],
                    latitude=loc_dict["latitude"],
                    category=data["category"],
                    description=data["description"]
                )
                
                # Link duplicate if detected
                if dup_check["is_duplicate"]:
                    complaint_db.duplicate_of = dup_check["existing_complaint_id"]
                    complaint_db.status = "UNDER_REVIEW" # Tag duplicate for admin review
                
                await self.complaint_repo.create(complaint_db)
                
                # Create user notification
                from services.notification_service import NotificationService
                from repositories.notification_repository import NotificationRepository
                notif_service = NotificationService(NotificationRepository(self.db))
                await notif_service.notify_complaint_submitted(citizen_id, complaint_id)
                
                await self.delete_session(session_id)
                
                success_msg = f"Your complaint has been submitted successfully! 🎉\n**Complaint ID**: {complaint_id}."
                if dup_check["is_duplicate"]:
                    success_msg += "\n*(Note: A similar complaint has been reported nearby. Our administrators will verify and merge duplicates.)*"
                    
                return session_id, success_msg, "SUBMIT_COMPLAINT", "START"
            else:
                await self.delete_session(session_id)
                return session_id, "Complaint reporting discarded.", "CANCEL_COMPLAINT", "START"

        # Default fallback
        await self.delete_session(session_id)
        return session_id, "I didn't quite catch that. How can I help you today?", "GENERAL_INFORMATION", "START"

    async def _track_complaint_by_id(self, complaint_id: str) -> str:
        complaint = await self.complaint_repo.get_by_id(complaint_id)
        if not complaint:
            return f"I couldn't find a complaint with ID {complaint_id}. Please verify the ID."
            
        status = complaint.get("status", "SUBMITTED")
        category = complaint.get("category", "OTHER")
        
        # Get department name
        dept_name = "the municipal department"
        dept_id = complaint.get("department_id")
        if dept_id:
            dept_repo = ComplaintRepository(self.db).db.departments
            dept = await dept_repo.find_one({"_id": ObjectId(dept_id)})
            if dept:
                dept_name = dept.get("name")
                
        return (
            f"Your complaint **{complaint_id}** is currently in **{status}** status.\n"
            f"Category: {category}\n"
            f"Assigned Department: {dept_name}."
        )
