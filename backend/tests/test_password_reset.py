import pytest
import datetime
import asyncio
from app.core import security
from app.core.database import get_db

@pytest.mark.asyncio
async def test_password_reset_flow(client):
    db = get_db()

    # Create a test citizen
    reg_payload = {
        "full_name": "Reset Citizen",
        "email": "resetcitizen@example.com",
        "phone": "+12345678901",
        "preferred_language": "en",
        "address": "123 Test St",
        "password": "Password123!",
        "role": "CITIZEN"
    }
    
    reg_resp = await client.post("/api/v1/auth/register", json=reg_payload)
    assert reg_resp.status_code == 201

    # 1. Valid forgot-password request
    forgot_payload = {"email": "resetcitizen@example.com"}
    response = await client.post("/api/v1/auth/forgot-password", json=forgot_payload)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["success"] is True
    assert "If an account exists" in res_data["message"]

    # Retrieve the token created in the DB
    token_doc = await db.password_reset_tokens.find_one({"used": False})
    assert token_doc is not None
    
    # 2. Rate limiting check (requesting again immediately should return 429)
    response_429 = await client.post("/api/v1/auth/forgot-password", json=forgot_payload)
    assert response_429.status_code == 429
    assert response_429.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"

    # 3. Unknown email check (should return generic 200 response)
    unknown_payload = {"email": "unknown@example.com"}
    unknown_resp = await client.post("/api/v1/auth/forgot-password", json=unknown_payload)
    assert unknown_resp.status_code == 200
    assert unknown_resp.json()["success"] is True
    assert "If an account exists" in unknown_resp.json()["message"]

    # We need to extract the raw token value. Since we only store token_hash in the database,
    # and we can't extract the raw token from the mail log in a test, let's generate a token
    # manually in the DB for our tests to test validations.
    import hashlib
    import secrets
    
    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    
    # Insert a valid reset token manually
    valid_token_doc = {
        "user_id": str(token_doc["user_id"]),
        "token_hash": token_hash,
        "expires_at": datetime.datetime.utcnow() + datetime.timedelta(minutes=30),
        "used": False,
        "created_at": datetime.datetime.utcnow()
    }
    await db.password_reset_tokens.insert_one(valid_token_doc)

    # 4. Password mismatch validation
    mismatch_payload = {
        "token": raw_token,
        "new_password": "NewPassword123!",
        "confirm_password": "DifferentPassword123!"
    }
    mismatch_resp = await client.post("/api/v1/auth/reset-password", json=mismatch_payload)
    assert mismatch_resp.status_code == 422 # Pydantic model validation error

    # 5. Weak password validations
    weak_passwords = [
        ("short1!", "Password must be at least 8 characters long"),
        ("nouppercase123!", "Password must contain at least one uppercase letter"),
        ("NOLOWERCASE123!", "Password must contain at least one lowercase letter"),
        ("NoSpecialChar123", "Password must contain at least one special character"),
        ("NoNumberHere!", "Password must contain at least one number")
    ]
    for weak_pass, err_msg in weak_passwords:
        weak_payload = {
            "token": raw_token,
            "new_password": weak_pass,
            "confirm_password": weak_pass
        }
        weak_resp = await client.post("/api/v1/auth/reset-password", json=weak_payload)
        assert weak_resp.status_code == 422

    # 6. Invalid token reset attempt
    invalid_payload = {
        "token": "malformed_or_non_existent_token_value",
        "new_password": "ValidNewPassword123!",
        "confirm_password": "ValidNewPassword123!"
    }
    invalid_resp = await client.post("/api/v1/auth/reset-password", json=invalid_payload)
    assert invalid_resp.status_code == 400
    assert invalid_resp.json()["error"]["code"] == "INVALID_TOKEN"

    # 7. Expired token reset attempt
    expired_token = secrets.token_urlsafe(32)
    expired_hash = hashlib.sha256(expired_token.encode()).hexdigest()
    
    await db.password_reset_tokens.insert_one({
        "user_id": str(token_doc["user_id"]),
        "token_hash": expired_hash,
        "expires_at": datetime.datetime.utcnow() - datetime.timedelta(seconds=1), # Expired 1 sec ago
        "used": False,
        "created_at": datetime.datetime.utcnow() - datetime.timedelta(minutes=31)
    })
    
    expired_payload = {
        "token": expired_token,
        "new_password": "ValidNewPassword123!",
        "confirm_password": "ValidNewPassword123!"
    }
    expired_resp = await client.post("/api/v1/auth/reset-password", json=expired_payload)
    assert expired_resp.status_code == 400
    assert expired_resp.json()["error"]["code"] == "EXPIRED_TOKEN"

    # 8. Successful password reset
    success_payload = {
        "token": raw_token,
        "new_password": "ValidNewPassword123!",
        "confirm_password": "ValidNewPassword123!"
    }
    success_resp = await client.post("/api/v1/auth/reset-password", json=success_payload)
    assert success_resp.status_code == 200
    assert success_resp.json()["success"] is True
    assert success_resp.json()["message"] == "Password reset successfully."

    # 9. Token reuse / single-use validation (trying to reuse the raw_token should fail)
    reuse_resp = await client.post("/api/v1/auth/reset-password", json=success_payload)
    assert reuse_resp.status_code == 400
    assert reuse_resp.json()["error"]["code"] == "TOKEN_ALREADY_USED"

    # 10. Existing session invalidation: Verify login with OLD password fails
    old_login_payload = {
        "email": "resetcitizen@example.com",
        "password": "Password123!"
    }
    old_login_resp = await client.post("/api/v1/auth/login", json=old_login_payload)
    assert old_login_resp.status_code == 401
    assert old_login_resp.json()["error"]["code"] == "INVALID_CREDENTIALS"

    # 11. Verify login with NEW password succeeds
    new_login_payload = {
        "email": "resetcitizen@example.com",
        "password": "ValidNewPassword123!"
    }
    new_login_resp = await client.post("/api/v1/auth/login", json=new_login_payload)
    assert new_login_resp.status_code == 200
    assert new_login_resp.json()["success"] is True
    assert "access_token" in new_login_resp.json()["data"]
