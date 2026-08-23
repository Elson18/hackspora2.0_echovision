import pytest
from app.services.ai_service import ai_service

@pytest.mark.asyncio
async def test_ai_fallback_analysis():
    # 1. Test Road classification
    road_desc = "There is a deep pothole in the middle of the road causing tire damage."
    res_road = await ai_service.analyze_complaint(road_desc)
    assert res_road["category"] == "ROAD"
    assert res_road["department"] == "Road Maintenance"
    assert "road" in res_road["keywords"]

    # 2. Test Streetlight classification
    light_desc = "All street lights are broken and it is completely dark at night."
    res_light = await ai_service.analyze_complaint(light_desc)
    assert res_light["category"] == "STREET_LIGHT"
    assert res_light["department"] == "Electrical"
    assert res_light["severity"] in ["HIGH", "CRITICAL"] # Contains dark/night

    # 3. Test Electricity wire hazard (Critical severity)
    power_desc = "A live electrical wire fell down after storm and is sparking. Serious danger of shock!"
    res_power = await ai_service.analyze_complaint(power_desc)
    assert res_power["category"] == "ELECTRICITY"
    assert res_power["severity"] == "CRITICAL"
