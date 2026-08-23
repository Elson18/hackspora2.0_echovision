import httpx
import logging
from typing import Any, Optional
from core.config import settings

logger = logging.getLogger(__name__)

class SpeechToTextProvider:
    async def transcribe(self, audio_file: Any, language: Optional[str] = None) -> str:
        raise NotImplementedError

class MockSpeechToTextProvider(SpeechToTextProvider):
    async def transcribe(self, audio_file: Any, language: Optional[str] = None) -> str:
        filename = getattr(audio_file, "filename", "").lower()
        if "pothole" in filename:
            return "There is a large pothole near my house"
        if "garbage" in filename or "kuppai" in filename:
            return "எங்கள் தெருவில் குப்பை நிறைய உள்ளது"
        if "traffic" in filename:
            return "traffic signal is not working"
        if "reopen" in filename:
            return "Please reopen my complaint"
        if "track" in filename:
            return "என் புகார் எங்கே இருக்கிறது?"
        
        # Default mock text
        return "There is a large pothole near my house"

class OpenAISpeechToTextProvider(SpeechToTextProvider):
    async def transcribe(self, audio_file: Any, language: Optional[str] = None) -> str:
        api_key = settings.STT_API_KEY or settings.AI_API_KEY
        api_url = f"{settings.AI_API_URL}/audio/transcriptions"
        
        headers = {
            "Authorization": f"Bearer {api_key}"
        }
        
        # Read the file content
        content = await audio_file.read()
        # Reset file pointer for any subsequent reads
        if hasattr(audio_file, "seek"):
            await audio_file.seek(0)
            
        files = {
            "file": (getattr(audio_file, "filename", "audio.mp3"), content, getattr(audio_file, "content_type", "audio/mpeg"))
        }
        
        data = {
            "model": "whisper-1"
        }
        if language:
            data["language"] = language
            
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                res = await client.post(api_url, headers=headers, files=files, data=data)
                
            if res.status_code == 200:
                return res.json().get("text", "")
            else:
                logger.error(f"OpenAI Speech-to-Text error response: {res.status_code} - {res.text}")
                raise Exception(f"OpenAI transcription failed with status code {res.status_code}")
        except Exception as e:
            logger.error(f"OpenAI transcription error: {str(e)}")
            raise


def get_stt_provider() -> SpeechToTextProvider:
    provider = settings.STT_PROVIDER.lower() if settings.STT_PROVIDER else "mock"
    if provider == "openai":
        return OpenAISpeechToTextProvider()
    return MockSpeechToTextProvider()
