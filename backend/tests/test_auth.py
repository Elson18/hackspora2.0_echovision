import pytest

@pytest.mark.asyncio
async def test_register_and_login(client):
    # 1. Register a Citizen
    reg_payload = {
        "full_name": "Test Citizen",
        "email": "testcitizen@example.com",
        "phone": "+12345678999",
        "preferred_language": "en",
        "address": "123 Test St",
        "password": "securepassword123",
        "role": "CITIZEN"
    }
    
    response = await client.post("/api/v1/auth/register", json=reg_payload)
    assert response.status_code == 201
    res_data = response.json()
    assert res_data["success"] is True
    assert res_data["data"]["email"] == "testcitizen@example.com"
    
    # 2. Login with valid credentials
    login_payload = {
        "email": "testcitizen@example.com",
        "password": "securepassword123"
    }
    response = await client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 200
    login_data = response.json()
    assert login_data["success"] is True
    assert "access_token" in login_data["data"]
    
    token = login_data["data"]["access_token"]
    
    # 3. Access /me endpoint
    headers = {"Authorization": f"Bearer {token}"}
    response = await client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 200
    me_data = response.json()
    assert me_data["success"] is True
    assert me_data["data"]["email"] == "testcitizen@example.com"
    
    # 4. Login with invalid password
    bad_login = {
        "email": "testcitizen@example.com",
        "password": "wrongpassword"
    }
    response = await client.post("/api/v1/auth/login", json=bad_login)
    assert response.status_code == 401
    bad_data = response.json()
    assert bad_data["success"] is False
    assert bad_data["error"]["code"] == "INVALID_CREDENTIALS"
