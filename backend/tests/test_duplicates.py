import pytest
from app.services.duplicate_service import DuplicateService
from app.repositories.complaint_repository import ComplaintRepository
from app.models.complaint import ComplaintDB, LocationDetails, GeoJSONPoint

from app.core.database import get_db

@pytest.mark.asyncio
async def test_duplicate_detection(setup_test_db):
    db = get_db()
    complaint_repo = ComplaintRepository(db)
    dup_service = DuplicateService(complaint_repo)
    
    # 1. Create a base complaint in database
    loc = LocationDetails(
        latitude=11.0168,
        longitude=76.9558,
        address="Coimbatore"
    )
    geojson = GeoJSONPoint(coordinates=[76.9558, 11.0168])
    
    base_complaint = ComplaintDB(
        complaint_id="CIV-2026-999999",
        citizen_id="citizen_xyz",
        title="Big Pothole",
        description="There is a major pothole causing accidents near the main block.",
        category="ROAD",
        location=loc,
        location_geom=geojson,
        status="SUBMITTED"
    )
    
    await complaint_repo.create(base_complaint)
    
    # 2. Test positive duplicate (similar description, same category, 30 meters away)
    dup_check_1 = await dup_service.detect_duplicate(
        longitude=76.9560, # very close
        latitude=11.0170,
        category="ROAD",
        description="There is a major pothole causing accidents near the main block gate."
    )
    assert dup_check_1["is_duplicate"] is True
    assert dup_check_1["existing_complaint_id"] == "CIV-2026-999999"
    assert dup_check_1["similarity_score"] > 0.60
    
    # 3. Test negative duplicate (different location: 4km away)
    dup_check_2 = await dup_service.detect_duplicate(
        longitude=76.9800, # far away
        latitude=11.0500,
        category="ROAD",
        description="There is a major pothole causing accidents near the main block."
    )
    assert dup_check_2["is_duplicate"] is False
    
    # 4. Test negative duplicate (different category)
    dup_check_3 = await dup_service.detect_duplicate(
        longitude=76.9560,
        latitude=11.0170,
        category="STREET_LIGHT", # different category
        description="There is a major pothole causing accidents near the main block."
    )
    assert dup_check_3["is_duplicate"] is False
