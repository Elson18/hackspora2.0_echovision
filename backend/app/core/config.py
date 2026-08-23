import os
from typing import List, Union
from pydantic import AnyHttpUrl, validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_ENV: str = "development"
    PORT: int = 8000
    
    # MongoDB Config
    MONGODB_URI: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "citizen_complaint_portal"
    
    # JWT Config
    JWT_SECRET_KEY: str = "supersecretkeychangeitinproduction12345"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    # Password reset token expiry (minutes)
    JWT_PASSWORD_RESET_EXPIRE_MINUTES: int = 15
    # Frontend base URL for reset links
    FRONTEND_URL: str = "http://localhost:5173"
    
    # AI Config
    AI_API_KEY: str = "mock-key"
    AI_MODEL: str = "gpt-4o-mini"
    AI_API_URL: str = "https://api.openai.com/v1"
    
    # Storage Config
    STORAGE_PROVIDER: str = "local"  # "local", "cloudinary", or "s3"
    STORAGE_BUCKET: str = "complaints-bucket"
    STORAGE_ACCESS_KEY: str = ""
    STORAGE_SECRET_KEY: str = ""
    
    # Geocoding Config
    GEOCODING_API_KEY: str = ""
    
    # CORS Config
    CORS_ORIGINS: Union[str, List[str]] = "http://localhost:3000,http://localhost:8000,http://localhost:5173"

    # SMTP Config
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = "no-reply@citizenportal.gov"

    # Frontend URL
    FRONTEND_URL: str = "http://localhost:5173"

    # Token Expiry Config
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 30

    # Multilingual & Voice Config
    DEFAULT_LANGUAGE: str = "en"
    SUPPORTED_LANGUAGES: str = "en,ta,hi,te,kn,ml"
    STT_PROVIDER: str = "mock"
    STT_API_KEY: str = ""
    TTS_PROVIDER: str = "mock"
    TTS_API_KEY: str = ""

    @property
    def cors_origins_list(self) -> List[str]:
        if isinstance(self.CORS_ORIGINS, str):
            return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
        return self.CORS_ORIGINS

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
