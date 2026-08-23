import pytest
import io
from app.core.database import get_db

@pytest.mark.asyncio
async def test_multilingual_endpoints(client):
    # 1. Get supported languages list
    resp = await client.get("/api/v1/languages")
    assert resp.status_code == 200
    res_data = resp.json()
    assert res_data["success"] is True
    assert len(res_data["data"]) == 6
    assert res_data["data"][0]["code"] == "en"
    assert res_data["data"][1]["code"] == "ta"

    # Authenticate citizen for preference updates
    reg_payload = {
        "full_name": "Multi Language Citizen",
        "email": "multilang@example.com",
        "phone": "+12345678902",
        "password": "Password123!",
        "role": "CITIZEN"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    
    login_resp = await client.post("/api/v1/auth/login", json={
        "email": "multilang@example.com",
        "password": "Password123!"
    })
    token = login_resp.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Update preference to valid language
    patch_resp = await client.patch("/api/v1/users/language", json={"language": "ta"}, headers=headers)
    assert patch_resp.status_code == 200
    assert patch_resp.json()["data"]["preferred_language"] == "ta"

    # 3. Reject invalid language codes
    invalid_patch = await client.patch("/api/v1/users/language", json={"language": "fr"}, headers=headers)
    assert invalid_patch.status_code == 400
    assert "not supported" in invalid_patch.json()["error"]["message"]


@pytest.mark.asyncio
async def test_accept_language_error_translation(client):
    reg_payload = {
        "full_name": "Error Translation Citizen",
        "email": "errtranslation@example.com",
        "phone": "+12345678905",
        "password": "Password123!",
        "role": "CITIZEN"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    
    login_resp = await client.post("/api/v1/auth/login", json={
        "email": "errtranslation@example.com",
        "password": "Password123!"
    })
    token = login_resp.json()["data"]["access_token"]

    # 1. In English
    headers_en = {"Accept-Language": "en", "Authorization": f"Bearer {token}"}
    resp_en = await client.get("/api/v1/complaints/CIV-0000-000000", headers=headers_en)
    assert resp_en.status_code == 404
    assert resp_en.json()["error"]["message"] == "Complaint not found."

    # 2. In Tamil
    headers_ta = {"Accept-Language": "ta", "Authorization": f"Bearer {token}"}
    resp_ta = await client.get("/api/v1/complaints/CIV-0000-000000", headers=headers_ta)
    assert resp_ta.status_code == 404
    assert resp_ta.json()["error"]["message"] == "இந்த புகார் கிடைக்கவில்லை."

    # 3. Fallback to English (for unsupported language codes)
    headers_fr = {"Accept-Language": "fr", "Authorization": f"Bearer {token}"}
    resp_fr = await client.get("/api/v1/complaints/CIV-0000-000000", headers=headers_fr)
    assert resp_fr.status_code == 404
    assert resp_fr.json()["error"]["message"] == "Complaint not found."


@pytest.mark.asyncio
async def test_chatbot_multilingual_text(client):
    # Register and login citizen
    reg_payload = {
        "full_name": "Chatbot Citizen",
        "email": "chatbotcitizen@example.com",
        "phone": "+12345678903",
        "password": "Password123!",
        "role": "CITIZEN"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    login_resp = await client.post("/api/v1/auth/login", json={
        "email": "chatbotcitizen@example.com",
        "password": "Password123!"
    })
    token = login_resp.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Post a message in Tamil and request Tamil response
    msg_payload = {
        "session_id": "session-123",
        "message": "எங்கள் தெருவில் பெரிய பள்ளம் உள்ளது",
        "language": "ta"
    }
    resp = await client.post("/api/v1/chatbot/message", json=msg_payload, headers=headers)
    assert resp.status_code == 200
    res_data = resp.json()["data"]
    assert res_data["detected_language"] == "ta"
    assert res_data["language"] == "ta"
    # Tamil response message from chatbot
    assert "இருப்பிடத்தை" in res_data["message"]


@pytest.mark.asyncio
async def test_chatbot_voice_and_speech(client):
    # Register and login citizen
    reg_payload = {
        "full_name": "Voice Citizen",
        "email": "voicecitizen@example.com",
        "phone": "+12345678904",
        "password": "Password123!",
        "role": "CITIZEN"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    login_resp = await client.post("/api/v1/auth/login", json={
        "email": "voicecitizen@example.com",
        "password": "Password123!"
    })
    token = login_resp.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Invalid audio extension validation
    bad_files = {"file": ("test.txt", b"some text content that is short", "text/plain")}
    bad_resp = await client.post("/api/v1/chatbot/voice", files=bad_files, data={"language": "en"}, headers=headers)
    assert bad_resp.status_code == 400
    assert bad_resp.json()["error"]["code"] == "INVALID_AUDIO_FORMAT"

    # 2. Empty/Corrupt audio validation
    empty_files = {"file": ("empty.wav", b"short bytes", "audio/wav")}
    empty_resp = await client.post("/api/v1/chatbot/voice", files=empty_files, data={"language": "en"}, headers=headers)
    assert empty_resp.status_code == 400
    assert empty_resp.json()["error"]["code"] == "EMPTY_AUDIO"

    # 3. Successful Speech-to-Text transcription and chatbot conversation
    valid_wav_data = b"MOCK_WAV_AUDIO_FILE_DATA_WITH_MINIMUM_LENGTH_BYTES_TO_PASS_VALIDATION_MORE_THAN_100_BYTES_HERE_1234567890_1234567890"
    files = {"file": ("pothole.wav", valid_wav_data, "audio/wav")}
    voice_resp = await client.post("/api/v1/chatbot/voice", files=files, data={"language": "en"}, headers=headers)
    assert voice_resp.status_code == 200
    res_data = voice_resp.json()["data"]
    assert res_data["transcript"] == "There is a large pothole near my house"
    assert res_data["language"] == "en"
    assert "location" in res_data["response"].lower()

    # 4. Text-to-Speech synthesis check
    speech_resp = await client.post("/api/v1/chatbot/speech", json={
        "text": "Your complaint has been submitted successfully",
        "language": "en"
    }, headers=headers)
    assert speech_resp.status_code == 200
    assert speech_resp.headers["content-type"] == "audio/mpeg"
    assert speech_resp.content == b"MOCK_MP3_AUDIO_DATA_FOR_CITIZEN_COMPLAINT_PORTAL"
