from fastapi import APIRouter, Depends, status
from typing import Optional
from core.database import get_db
from core.security import RoleChecker
from repositories.user_repository import UserRepository
from services.auth_service import AuthService
from schemas.auth import UserRegister, UserResponse

router = APIRouter(prefix="/officers", tags=["Officer Management"])

admin_checker = RoleChecker(allowed_roles=["ADMIN", "SUPER_ADMIN"])

def get_user_repo(db=Depends(get_db)) -> UserRepository:
    return UserRepository(db)

def get_auth_service(db=Depends(get_db)) -> AuthService:
    return AuthService(UserRepository(db))

@router.get("", response_model=dict)
async def list_officers(
    department_id: Optional[str] = None,
    current_user: dict = Depends(admin_checker),
    repo: UserRepository = Depends(get_user_repo)
):
    officers = await repo.list_by_role("OFFICER", department_id)
    serialized = [UserResponse.model_validate(o).model_dump(by_alias=True) for o in officers]
    return {
        "success": True,
        "data": serialized
    }

@router.post("", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_officer(
    payload: UserRegister,
    current_user: dict = Depends(admin_checker),
    auth_service: AuthService = Depends(get_auth_service)
):
    # Enforce role officer
    payload.role = "OFFICER"
    user = await auth_service.register_user(payload)
    return {
        "success": True,
        "data": UserResponse.model_validate(user).model_dump(by_alias=True)
    }

@router.get("/{id}", response_model=dict)
async def get_officer(
    id: str,
    current_user: dict = Depends(admin_checker),
    repo: UserRepository = Depends(get_user_repo)
):
    from core.exceptions import PortalException
    user = await repo.get_by_id(id)
    if not user or user.get("role") != "OFFICER":
        raise PortalException(code="OFFICER_NOT_FOUND", message="Officer not found", status_code=404)
    return {
        "success": True,
        "data": UserResponse.model_validate(user).model_dump(by_alias=True)
    }

@router.patch("/{id}", response_model=dict)
async def update_officer(
    id: str,
    department_id: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: dict = Depends(admin_checker),
    repo: UserRepository = Depends(get_user_repo)
):
    from core.exceptions import PortalException
    user = await repo.get_by_id(id)
    if not user or user.get("role") != "OFFICER":
        raise PortalException(code="OFFICER_NOT_FOUND", message="Officer not found", status_code=404)
        
    update_data = {}
    if department_id is not None:
        # Check if department exists
        from repositories.department_repository import DepartmentRepository
        dept_repo = DepartmentRepository(repo.collection.database)
        dept = await dept_repo.get_by_id(department_id)
        if not dept:
            raise PortalException(code="DEPARTMENT_NOT_FOUND", message="Department not found", status_code=404)
        update_data["department_id"] = department_id
        
    if is_active is not None:
        update_data["is_active"] = is_active

    updated = await repo.update(id, update_data)
    return {
        "success": True,
        "data": UserResponse.model_validate(updated).model_dump(by_alias=True)
    }
