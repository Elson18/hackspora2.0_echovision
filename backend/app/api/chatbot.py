from fastapi import APIRouter, Depends, UploadFile, File, Form, Response, status
from typing import Optional
from pydantic import BaseModel
import os

from core.database import get_db
from core.security import get_current_user
from core.exceptions import PortalException
from repositories.complaint_repository import ComplaintRepository
from services.chatbot_service import ChatbotService
from schemas.chatbot import ChatbotRequest, ChatbotResponse
from services.stt_provider import get_stt_provider
from services.tts_provider import get_tts_provider

router = APIRouter(prefix="/chatbot", tags=["AI Chatbot"])

class SpeechRequest(BaseModel):
    text: str
    language: str = "en"

def get_chatbot_service(db=Depends(get_db)) -> ChatbotService:
    complaint_repo = ComplaintRepository(db)
    return ChatbotService(db, complaint_repo)

@router.post("/message", response_model=dict)
async def chatbot_message(
    payload: ChatbotRequest,
    current_user: dict = Depends(get_current_user),
    chatbot_service: ChatbotService = Depends(get_chatbot_service)
):
    citizen_id = str(current_user["_id"])
    session_id, response_msg, intent, next_step, lang, detected_lang = await chatbot_service.process_message(
        session_id=payload.session_id,
        message=payload.message,
        citizen_id=citizen_id,
        language=payload.language
    )
    
    return {
        "success": True,
        "data": ChatbotResponse(
            session_id=session_id,
            message=response_msg,
            intent=intent,
            next_step=next_step,
            language=lang,
            detected_language=detected_lang
        ).model_dump()
    }

@router.post("/voice", response_model=dict)
async def chatbot_voice(
    file: UploadFile = File(...),
    session_id: Optional[str] = Form(None),
    language: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user),
    chatbot_service: ChatbotService = Depends(get_chatbot_service)
):
    # Validate MIME type and file extension
    filename = file.filename.lower()
    allowed_extensions = {".wav", ".mp3", ".m4a", ".webm", ".ogg"}
    _, ext = os.path.splitext(filename)
    if ext not in allowed_extensions:
        raise PortalException(
            code="INVALID_AUDIO_FORMAT",
            message="Unsupported audio file format. Allowed formats: wav, mp3, m4a, webm, ogg.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    # Validate Size limits (e.g. 10MB limit)
    MAX_SIZE = 10 * 1024 * 1024
    content = await file.read()
    await file.seek(0)
    
    if len(content) > MAX_SIZE:
        raise PortalException(
            code="AUDIO_TOO_LARGE",
            message="Audio file is too large. Maximum allowed size is 10MB.",
            status_code=status.HTTP_400_BAD_REQUEST
        )
        
    if len(content) < 100:  # Check empty or extremely short file
        raise PortalException(
            code="EMPTY_AUDIO",
            message="Audio file is empty or corrupted.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    # Transcribe speech
    stt_provider = get_stt_provider()
    try:
        transcript = await stt_provider.transcribe(file, language)
    except Exception as e:
        raise PortalException(
            code="STT_FAILED",
            message=f"Speech transcription failed: {str(e)}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    if not transcript.strip():
        raise PortalException(
            code="EMPTY_TRANSCRIPT",
            message="Could not recognize any speech in the audio.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    # Process transcript through chatbot
    citizen_id = str(current_user["_id"])
    session_id, response_msg, intent, next_step, active_lang, detected_lang = await chatbot_service.process_message(
        session_id=session_id,
        message=transcript,
        citizen_id=citizen_id,
        language=language or "en"
    )

    # Voice session lightweight metadata logging (stored in DB voice_sessions)
    from datetime import datetime
    await chatbot_service.db.voice_sessions.insert_one({
        "session_id": session_id,
        "user_id": citizen_id,
        "language": active_lang,
        "transcript": transcript,
        "intent": intent,
        "created_at": datetime.utcnow()
    })

    return {
        "success": True,
        "data": {
            "transcript": transcript,
            "language": active_lang,
            "intent": intent,
            "response": response_msg,
            "next_step": next_step
        }
    }

@router.post("/speech")
async def chatbot_speech(
    payload: SpeechRequest,
    current_user: dict = Depends(get_current_user)
):
    tts_provider = get_tts_provider()
    try:
        audio_bytes = await tts_provider.synthesize(payload.text, payload.language)
    except Exception as e:
        raise PortalException(
            code="TTS_FAILED",
            message=f"Speech synthesis failed: {str(e)}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    return Response(content=audio_bytes, media_type="audio/mpeg")
