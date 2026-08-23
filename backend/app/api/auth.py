from fastapi import APIRouter, Depends, status
from core.database import get_db
from core.security import get_current_user
from repositories.user_repository import UserRepository
from repositories.token_repository import TokenRepository
from services.auth_service import AuthService
from services.reset_service import ResetService
from schemas.auth import UserRegister, UserLogin, Token, TokenRefreshRequest, UserResponse, ForgotPasswordRequest, ResetPasswordRequest

router = APIRouter(prefix="/auth", tags=["Authentication"])

def get_auth_service(db=Depends(get_db)) -> AuthService:
    return AuthService(UserRepository(db))

@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserRegister, auth_service: AuthService = Depends(get_auth_service)):
    user = await auth_service.register_user(user_in)
    # Serialize custom MongoDB UserResponse format
    return {
        "success": True,
        "data": UserResponse.model_validate(user).model_dump(by_alias=True)
    }

@router.post("/login", response_model=dict)
async def login(credentials: UserLogin, auth_service: AuthService = Depends(get_auth_service)):
    tokens = await auth_service.login_user(credentials.email, credentials.password)
    return {
        "success": True,
        "data": tokens.model_dump()
    }

@router.post("/refresh", response_model=dict)
async def refresh(refresh_req: TokenRefreshRequest, auth_service: AuthService = Depends(get_auth_service)):
    tokens = await auth_service.refresh_tokens(refresh_req.refresh_token)
    return {
        "success": True,
        "data": tokens.model_dump()
    }

@router.get("/me", response_model=dict)
async def me(current_user: dict = Depends(get_current_user)):
    return {
        "success": True,
        "data": UserResponse.model_validate(current_user).model_dump(by_alias=True)
    }

@router.post("/logout", response_model=dict)
async def logout():
    return {
        "success": True,
        "data": {"message": "Successfully logged out. Please clear your credentials from storage."}
    }


def get_reset_service(db=Depends(get_db)) -> ResetService:
    return ResetService(UserRepository(db), TokenRepository(db))

@router.post("/forgot-password", response_model=dict)
async def forgot_password(req: ForgotPasswordRequest, reset_service: ResetService = Depends(get_reset_service)):
    await reset_service.request_password_reset(req.email)
    return {
        "success": True,
        "message": "If an account exists with this email, a password reset link has been sent."
    }

@router.post("/reset-password", response_model=dict)
async def reset_password(req: ResetPasswordRequest, reset_service: ResetService = Depends(get_reset_service)):
    await reset_service.reset_password(req.token, req.new_password)
    return {
        "success": True,
        "message": "Password reset successfully."
    }
