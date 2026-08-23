from fastapi import APIRouter, Depends, status
from core.database import get_db
from core.security import RoleChecker, get_current_user
from repositories.department_repository import DepartmentRepository
from models.department import DepartmentDB
from schemas.department import DepartmentCreate, DepartmentUpdate, DepartmentResponse

router = APIRouter(prefix="/departments", tags=["Department Management"])

# Dependency to check admin permissions
admin_checker = RoleChecker(allowed_roles=["ADMIN", "SUPER_ADMIN"])

def get_dept_repo(db=Depends(get_db)) -> DepartmentRepository:
    return DepartmentRepository(db)

@router.get("", response_model=dict)
async def get_departments(
    current_user: dict = Depends(get_current_user),
    repo: DepartmentRepository = Depends(get_dept_repo)
):
    depts = await repo.list_all()
    serialized = [DepartmentResponse.model_validate(d).model_dump(by_alias=True) for d in depts]
    return {
        "success": True,
        "data": serialized
    }

@router.post("", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_department(
    payload: DepartmentCreate,
    current_user: dict = Depends(admin_checker),
    repo: DepartmentRepository = Depends(get_dept_repo)
):
    from core.exceptions import PortalException
    existing = await repo.get_by_name(payload.name)
    if existing:
        raise PortalException(code="DEPARTMENT_ALREADY_EXISTS", message="Department name already exists", status_code=400)
        
    dept_db = DepartmentDB(
        name=payload.name,
        description=payload.description
    )
    created = await repo.create(dept_db)
    return {
        "success": True,
        "data": DepartmentResponse.model_validate(created).model_dump(by_alias=True)
    }

@router.patch("/{id}", response_model=dict)
async def update_department(
    id: str,
    payload: DepartmentUpdate,
    current_user: dict = Depends(admin_checker),
    repo: DepartmentRepository = Depends(get_dept_repo)
):
    from core.exceptions import PortalException
    updated = await repo.update(dept_id=id, name=payload.name, description=payload.description)
    if not updated:
        raise PortalException(code="DEPARTMENT_NOT_FOUND", message="Department not found", status_code=404)
    return {
        "success": True,
        "data": DepartmentResponse.model_validate(updated).model_dump(by_alias=True)
    }

@router.delete("/{id}", response_model=dict)
async def delete_department(
    id: str,
    current_user: dict = Depends(admin_checker),
    repo: DepartmentRepository = Depends(get_dept_repo)
):
    from core.exceptions import PortalException
    success = await repo.delete(id)
    if not success:
        raise PortalException(code="DEPARTMENT_NOT_FOUND", message="Department not found or could not be deleted", status_code=404)
    return {
        "success": True,
        "data": {"message": "Department deleted successfully"}
    }
