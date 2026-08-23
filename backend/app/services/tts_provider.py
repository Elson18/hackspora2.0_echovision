import httpx
import logging
from core.config import settings

logger = logging.getLogger(__name__)

class TextToSpeechProvider:
    async def synthesize(self, text: str, language: str) -> bytes:
        raise NotImplementedError

class MockTextToSpeechProvider(TextToSpeechProvider):
    async def synthesize(self, text: str, language: str) -> bytes:
        logger.info(f"Mock text-to-speech synthesis requested: text='{text}', language='{language}'")
        # Return a simple mock WAV/MP3 header/bytes for client testing
        return b"MOCK_MP3_AUDIO_DATA_FOR_CITIZEN_COMPLAINT_PORTAL"

class OpenAITextToSpeechProvider(TextToSpeechProvider):
    async def synthesize(self, text: str, language: str) -> bytes:
        api_key = settings.TTS_API_KEY or settings.AI_API_KEY
        api_url = f"{settings.AI_API_URL}/audio/speech"
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "tts-1",
            "input": text,
            "voice": "alloy",
            "response_format": "mp3"
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                res = await client.post(api_url, headers=headers, json=payload)
                
            if res.status_code == 200:
                return res.content
            else:
                logger.error(f"OpenAI Text-to-Speech error response: {res.status_code} - {res.text}")
                raise Exception(f"OpenAI speech synthesis failed with status code {res.status_code}")
        except Exception as e:
            logger.error(f"OpenAI speech synthesis error: {str(e)}")
            raise

def get_tts_provider() -> TextToSpeechProvider:
    provider = settings.TTS_PROVIDER.lower() if settings.TTS_PROVIDER else "mock"
    if provider == "openai":
        return OpenAITextToSpeechProvider()
    return MockTextToSpeechProvider()
