from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from core.database import get_db
from core.config import settings
from core.exceptions import PortalException
from core.security import get_current_user
from repositories.user_repository import UserRepository

router = APIRouter(tags=["Users"])

class LanguagePreferenceUpdate(BaseModel):
    language: str = Field(..., pattern="^[a-z]{2}$")

@router.get("/languages", response_model=dict)
async def get_supported_languages():
    # Return structured support information matching exact spec format
    languages = [
        {"code": "en", "name": "English", "native_name": "English"},
        {"code": "ta", "name": "Tamil", "native_name": "தமிழ்"},
        {"code": "hi", "name": "Hindi", "native_name": "हिन्दी"},
        {"code": "te", "name": "Telugu", "native_name": "తెలుగు"},
        {"code": "kn", "name": "Kannada", "native_name": "ಕನ್ನಡ"},
        {"code": "ml", "name": "Malayalam", "native_name": "മലയാളം"}
    ]
    return {
        "success": True,
        "data": languages
    }

@router.patch("/users/language", response_model=dict)
async def update_language_preference(
    payload: LanguagePreferenceUpdate,
    current_user: dict = Depends(get_current_user),
    db = Depends(get_db)
):
    supported = [lang.strip().lower() for lang in settings.SUPPORTED_LANGUAGES.split(",")]
    target_lang = payload.language.lower()
    
    if target_lang not in supported:
        raise PortalException(
            code="UNSUPPORTED_LANGUAGE",
            message=f"Language '{target_lang}' is not supported.",
            status_code=status.HTTP_400_BAD_REQUEST
        )
        
    # Save choice in database
    user_repo = UserRepository(db)
    updated_user = await user_repo.update(str(current_user["_id"]), {"preferred_language": target_lang})
    if not updated_user:
        raise PortalException(
            code="USER_NOT_FOUND",
            message="User not found.",
            status_code=status.HTTP_400_BAD_REQUEST
        )
        
    return {
        "success": True,
        "message": "Language preference updated successfully.",
        "data": {
            "preferred_language": target_lang
        }
    }
