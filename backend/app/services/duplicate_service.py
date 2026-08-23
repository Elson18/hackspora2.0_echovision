import difflib
from typing import Dict, Any, Optional
from repositories.complaint_repository import ComplaintRepository

class DuplicateService:
    def __init__(self, complaint_repo: ComplaintRepository):
        self.complaint_repo = complaint_repo

    async def detect_duplicate(
        self,
        longitude: float,
        latitude: float,
        category: str,
        description: str,
        radius_meters: float = 300.0,
        similarity_threshold: float = 0.65
    ) -> Dict[str, Any]:
        """
        Queries nearby complaints matching the same category, calculates description similarity,
        and returns duplicate assessment.
        """
        # Find nearby complaints with the same category within radius_meters
        nearby_complaints = await self.complaint_repo.find_nearby_complaints(
            lng=longitude,
            lat=latitude,
            max_distance_meters=radius_meters,
            category=category
        )
        
        highest_score = 0.0
        duplicate_id = None
        
        desc_clean = description.strip().lower()
        
        for complaint in nearby_complaints:
            # Skip resolved/closed complaints in duplicate mapping, or compare all
            # It's usually better to check active complaints (not CLOSED / RESOLVED)
            if complaint.get("status") in ["CLOSED", "RESOLVED"]:
                continue
                
            comp_desc_clean = complaint.get("description", "").strip().lower()
            
            # Simple token overlap or SequenceMatcher for similarity
            matcher = difflib.SequenceMatcher(None, desc_clean, comp_desc_clean)
            similarity = matcher.ratio()
            
            if similarity > highest_score:
                highest_score = similarity
                duplicate_id = complaint.get("complaint_id")

        is_duplicate = highest_score >= similarity_threshold
        
        return {
            "is_duplicate": is_duplicate,
            "similarity_score": round(highest_score, 2),
            "existing_complaint_id": duplicate_id if is_duplicate else None
        }
