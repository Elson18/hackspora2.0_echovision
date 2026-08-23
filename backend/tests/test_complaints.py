import pytest

@pytest.mark.asyncio
async def test_complaint_lifecycle(client):
    # 1. Create Citizen, Officer, and Admin
    # Citizen
    await client.post("/api/v1/auth/register", json={
        "full_name": "Citizen A", "email": "citizena@example.com", "phone": "+19999999901",
        "preferred_language": "en", "password": "password123", "role": "CITIZEN"
    })
    c_login = await client.post("/api/v1/auth/login", json={"email": "citizena@example.com", "password": "password123"})
    citizen_token = c_login.json()["data"]["access_token"]
    citizen_headers = {"Authorization": f"Bearer {citizen_token}"}
    
    # Department
    admin_setup = await client.post("/api/v1/auth/register", json={
        "full_name": "Admin A", "email": "admina@example.com", "phone": "+19999999902",
        "preferred_language": "en", "password": "password123", "role": "ADMIN"
    })
    adm_login = await client.post("/api/v1/auth/login", json={"email": "admina@example.com", "password": "password123"})
    admin_token = adm_login.json()["data"]["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    
    dept_res = await client.post("/api/v1/departments", json={"name": "Roads Dept", "description": "Roads repair"}, headers=admin_headers)
    assert dept_res.status_code == 201
    dept_id = dept_res.json()["data"]["_id"]
    
    # Officer
    await client.post("/api/v1/auth/register", json={
        "full_name": "Officer B", "email": "officerb@example.com", "phone": "+19999999903",
        "preferred_language": "en", "password": "password123", "role": "OFFICER", "department_id": dept_id
    })
    o_login = await client.post("/api/v1/auth/login", json={"email": "officerb@example.com", "password": "password123"})
    officer_token = o_login.json()["data"]["access_token"]
    officer_headers = {"Authorization": f"Bearer {officer_token}"}
    
    # 2. Citizen creates a complaint
    complaint_payload = {
        "title": "Big Pothole in Gandhipuram",
        "description": "A very dangerous deep pothole near the school gate causing blockages.",
        "category": "ROAD",
        "subcategory": "POTHOLE",
        "location": {
            "latitude": 11.0168,
            "longitude": 76.9558,
            "address": "Gandhipuram, Coimbatore"
        },
        "urgency_level": "HIGH"
    }
    
    create_res = await client.post("/api/v1/complaints", json=complaint_payload, headers=citizen_headers)
    assert create_res.status_code == 201
    c_data = create_res.json()["data"]
    complaint_id = c_data["complaint_id"]
    assert c_data["status"] == "SUBMITTED"
    
    # 3. Add Comments
    comment_res = await client.post(
        f"/api/v1/complaints/{complaint_id}/comments",
        json={"comment": "Please fix this quickly!"},
        headers=citizen_headers
    )
    assert comment_res.status_code == 200
    
    # 4. Admin assigns complaint to Officer
    # Retrieve officer profile id
    officer_profile_res = await client.get("/api/v1/officers", headers=admin_headers)
    officer_id = officer_profile_res.json()["data"][0]["_id"]
    
    assign_payload = {
        "department_id": dept_id,
        "officer_id": officer_id
    }
    assign_res = await client.post(
        f"/api/v1/complaints/{complaint_id}/assign",
        json=assign_payload,
        headers=admin_headers
    )
    assert assign_res.status_code == 200
    assert assign_res.json()["data"]["status"] == "ASSIGNED"
    
    # 5. Officer marks status to IN_PROGRESS via PATCH
    patch_res = await client.patch(
        f"/api/v1/complaints/{complaint_id}",
        json={"status": "IN_PROGRESS"},
        headers=officer_headers
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["data"]["status"] == "IN_PROGRESS"
    
    # 6. Officer resolves complaint
    resolve_res = await client.post(
        f"/api/v1/complaints/{complaint_id}/resolve",
        json={"resolution_notes": "Filled the pothole with asphalt overlay."},
        headers=officer_headers
    )
    assert resolve_res.status_code == 200
    assert resolve_res.json()["data"]["status"] == "RESOLVED"
    
    # 7. Citizen submits feedback
    feedback_res = await client.post(
        f"/api/v1/complaints/{complaint_id}/feedback",
        json={"rating": 5, "comment": "Great work, thank you!"},
        headers=citizen_headers
    )
    assert feedback_res.status_code == 200
    assert feedback_res.json()["data"]["status"] == "CLOSED"
    
    # 8. Security Guard: Citizen cannot assign complaints
    assign_fail = await client.post(
        f"/api/v1/complaints/{complaint_id}/assign",
        json=assign_payload,
        headers=citizen_headers
    )
    assert assign_fail.status_code == 403
