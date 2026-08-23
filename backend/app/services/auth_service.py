from datetime import timedelta
from typing import Optional
from fastapi import status
from core.exceptions import PortalException
from core import security
from models.user import UserDB
from repositories.user_repository import UserRepository
from schemas.auth import UserRegister, Token
from core.config import settings
from services.notification_service import NotificationService
from repositories.notification_repository import NotificationRepository

class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def register_user(self, user_in: UserRegister) -> dict:
        # Check if email is already taken
        existing_user = await self.user_repo.get_by_email(user_in.email)
        if existing_user:
            raise PortalException(
                code="EMAIL_TAKEN",
                message="An account with this email address already exists",
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        # Hash password and save
        hashed_password = security.get_password_hash(user_in.password)
        
        user_db = UserDB(
            full_name=user_in.full_name,
            email=user_in.email,
            phone=user_in.phone,
            password_hash=hashed_password,
            role=user_in.role,
            profile_image=user_in.profile_image,
            preferred_language=user_in.preferred_language,
            address=user_in.address,
            department_id=user_in.department_id
        )
        
        return await self.user_repo.create(user_db)

    async def login_user(self, email: str, password: str) -> Token:
        user = await self.user_repo.get_by_email(email)
        if not user or not security.verify_password(password, user["password_hash"]):
            raise PortalException(
                code="INVALID_CREDENTIALS",
                message="Incorrect email or password",
                status_code=status.HTTP_401_UNAUTHORIZED
            )
            
        if not user.get("is_active", True):
            raise PortalException(
                code="USER_INACTIVE",
                message="Your account is deactivated",
                status_code=status.HTTP_401_UNAUTHORIZED
            )
            
        # Create tokens
        access_token = security.create_access_token(
            data={"sub": user["email"], "role": user["role"], "user_id": str(user["_id"])}
        )
        refresh_token = security.create_refresh_token(
            data={"sub": user["email"], "role": user["role"], "user_id": str(user["_id"])}
        )
        
        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            user=user
        )

    async def refresh_tokens(self, refresh_token: str) -> Token:
        payload = security.decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise PortalException(
                code="INVALID_TOKEN",
                message="Refresh token required",
                status_code=status.HTTP_401_UNAUTHORIZED
            )
            
        email = payload.get("sub")
        role = payload.get("role")
        user_id = payload.get("user_id")
        
        user = await self.user_repo.get_by_id(user_id)
        if not user or not user.get("is_active", True):
            raise PortalException(
                code="USER_INACTIVE",
                message="User account associated with this token is inactive",
                status_code=status.HTTP_401_UNAUTHORIZED
            )
            
        new_access = security.create_access_token(
            data={"sub": email, "role": role, "user_id": user_id}
        )
        new_refresh = security.create_refresh_token(
            data={"sub": email, "role": role, "user_id": user_id}
        )
        
        return Token(
            access_token=new_access,
            refresh_token=new_refresh,
            user=user
        )

    async def send_password_reset(self, email: str) -> dict:
        user = await self.user_repo.get_by_email(email)
        # Do not reveal existence of account in response
        if not user:
            return {"message": "If an account exists, a reset link has been sent."}

        token = security.create_password_reset_token(
            data={"sub": user["email"], "user_id": str(user["_id"]) }
        )

        frontend = settings.FRONTEND_URL.rstrip('/')
        reset_link = f"{frontend}/reset-password?token={token}"

        # Use notification service to send email (stubbed provider logs)
        db = self.user_repo.collection.database
        notif_repo = NotificationRepository(db)
        notif_service = NotificationService(notif_repo)
        message = f"To reset your password, click the following link: {reset_link}"
        await notif_service.send_notification(str(user.get("_id")), "Password Reset", message)

        return {"message": "If an account exists, a reset link has been sent."}

    async def reset_password(self, token: str, new_password: str) -> dict:
        payload = security.decode_token(token)
        if payload.get("type") != "password_reset":
            raise PortalException(
                code="INVALID_TOKEN",
                message="Password reset token required",
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        user_id = payload.get("user_id")
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise PortalException(
                code="USER_NOT_FOUND",
                message="User not found",
                status_code=status.HTTP_404_NOT_FOUND
            )

        hashed = security.get_password_hash(new_password)
        updated = await self.user_repo.update(user_id, {"password_hash": hashed})
        return {"message": "Password has been successfully reset."}
