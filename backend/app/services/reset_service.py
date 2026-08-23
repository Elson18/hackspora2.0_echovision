import hashlib
import secrets
from datetime import datetime, timedelta
import logging
from fastapi import status
from core.config import settings
from core.exceptions import PortalException
from core import security
from models.password_reset_token import PasswordResetTokenDB
from repositories.user_repository import UserRepository
from repositories.token_repository import TokenRepository
from services.email_service import EmailService

logger = logging.getLogger(__name__)

class ResetService:
    def __init__(self, user_repo: UserRepository, token_repo: TokenRepository):
        self.user_repo = user_repo
        self.token_repo = token_repo

    async def request_password_reset(self, email: str) -> bool:
        # Find user by email
        user = await self.user_repo.get_by_email(email)
        if not user:
            # Generic success response to prevent email enumeration
            logger.info(f"Password reset requested for non-existent email: {email}")
            return True

        user_id = str(user["_id"])

        # Rate Limiting: Check if a reset token was created for this user in the last 60 seconds
        # We find the most recent token for this user
        cursor = self.token_repo.collection.find({"user_id": user_id}).sort("created_at", -1).limit(1)
        recent_tokens = await cursor.to_list(length=1)
        if recent_tokens:
            last_created = recent_tokens[0]["created_at"]
            if datetime.utcnow() - last_created < timedelta(seconds=60):
                logger.warning(f"Rate limit hit for forgot password request: {email}")
                raise PortalException(
                    code="RATE_LIMIT_EXCEEDED",
                    message="Too many password reset requests. Please wait before trying again.",
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS
                )

        # Invalidate all existing tokens for this user
        await self.token_repo.invalidate_all_for_user(user_id)

        # Generate a cryptographically secure token
        raw_token = secrets.token_urlsafe(32)
        
        # Hash the token before storing
        token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
        
        # Calculate expiry
        expires_at = datetime.utcnow() + timedelta(minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES)
        
        # Create token doc
        token_db = PasswordResetTokenDB(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            used=False
        )
        
        await self.token_repo.create(token_db)
        
        # Dispatch email
        EmailService.send_reset_email(user["email"], raw_token)
        return True

    async def reset_password(self, token: str, new_password: str) -> bool:
        # Hash the raw token
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        
        # Find token doc
        token_doc = await self.token_repo.find_by_hash(token_hash)
        if not token_doc:
            raise PortalException(
                code="INVALID_TOKEN",
                message="The password reset token is invalid.",
                status_code=status.HTTP_400_BAD_REQUEST
            )
            
        if token_doc["used"]:
            raise PortalException(
                code="TOKEN_ALREADY_USED",
                message="This password reset token has already been used.",
                status_code=status.HTTP_400_BAD_REQUEST
            )
            
        if token_doc["expires_at"] < datetime.utcnow():
            raise PortalException(
                code="EXPIRED_TOKEN",
                message="This password reset token has expired.",
                status_code=status.HTTP_400_BAD_REQUEST
            )

        user_id = token_doc["user_id"]
        
        # Update user's password
        hashed_password = security.get_password_hash(new_password)
        updated_user = await self.user_repo.update(user_id, {"password_hash": hashed_password})
        if not updated_user:
            raise PortalException(
                code="USER_NOT_FOUND",
                message="User not found.",
                status_code=status.HTTP_400_BAD_REQUEST
            )
            
        # Invalidate the token
        await self.token_repo.mark_as_used(token_doc["_id"])
        
        # Invalidate previous reset tokens for the user as a safety precaution
        await self.token_repo.invalidate_all_for_user(user_id)
        
        logger.info(f"Password reset successfully completed for user: {user_id}")
        return True
