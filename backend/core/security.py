from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from core.config import settings
from core.exceptions import PortalException

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login", auto_error=False)

class TokenData(BaseModel):
    email: str
    role: str
    user_id: str

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm="HS256")
    return encoded_jwt

def create_refresh_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm="HS256")
    return encoded_jwt

def create_password_reset_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_PASSWORD_RESET_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "password_reset"})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm="HS256")
    return encoded_jwt

def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=["HS256"])
        return payload
    except JWTError:
        raise PortalException(
            code="INVALID_TOKEN",
            message="Could not validate credentials",
            status_code=status.HTTP_401_UNAUTHORIZED
        )

# Dependency for retrieving current active user
async def get_current_user(token: Optional[str] = Depends(oauth2_scheme)) -> dict:
    if not token:
        raise PortalException(
            code="UNAUTHORIZED",
            message="Not authenticated",
            status_code=status.HTTP_401_UNAUTHORIZED
        )
    payload = decode_token(token)
    if payload.get("type") != "access":
        raise PortalException(
            code="INVALID_TOKEN",
            message="Access token required",
            status_code=status.HTTP_401_UNAUTHORIZED
        )
    
    email: str = payload.get("sub")
    role: str = payload.get("role")
    user_id: str = payload.get("user_id")
    if email is None or role is None or user_id is None:
        raise PortalException(
            code="INVALID_TOKEN",
            message="Invalid token structure",
            status_code=status.HTTP_401_UNAUTHORIZED
        )
    
    # We fetch the full user from database using user_repository to ensure it exists and is active
    from repositories.user_repository import UserRepository
    from core.database import get_db
    
    db = get_db()
    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(user_id)
    if not user:
        raise PortalException(
            code="USER_NOT_FOUND",
            message="User associated with this token does not exist",
            status_code=status.HTTP_401_UNAUTHORIZED
        )
    if not user.get("is_active", True):
        raise PortalException(
            code="USER_INACTIVE",
            message="User account is deactivated",
            status_code=status.HTTP_401_UNAUTHORIZED
        )
    return user

# Dependency for checking user roles
class RoleChecker:
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: dict = Depends(get_current_user)) -> dict:
        user_role = current_user.get("role")
        
        # Super admin has bypass to all roles or we check explicitly
        if user_role == "SUPER_ADMIN":
            return current_user
            
        if user_role not in self.allowed_roles:
            raise PortalException(
                code="FORBIDDEN",
                message="You do not have permission to perform this action",
                status_code=status.HTTP_403_FORBIDDEN
            )
        return current_user
