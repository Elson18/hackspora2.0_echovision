from fastapi import APIRouter, Depends
from core.database import get_db
from core.security import RoleChecker
from repositories.complaint_repository import ComplaintRepository
from services.analytics_service import AnalyticsService

router = APIRouter(prefix="/admin", tags=["Admin Operations"])

admin_checker = RoleChecker(allowed_roles=["ADMIN", "SUPER_ADMIN"])

def get_analytics_service(db=Depends(get_db)) -> AnalyticsService:
    return AnalyticsService(ComplaintRepository(db))

@router.get("/dashboard", response_model=dict)
async def get_dashboard(
    current_user: dict = Depends(admin_checker),
    service: AnalyticsService = Depends(get_analytics_service)
):
    metrics = await service.get_dashboard_metrics()
    return {
        "success": True,
        "data": metrics
    }

@router.get("/analytics/categories", response_model=dict)
async def get_categories_analytics(
    current_user: dict = Depends(admin_checker),
    service: AnalyticsService = Depends(get_analytics_service)
):
    data = await service.get_category_analytics()
    return {"success": True, "data": data}

@router.get("/analytics/status", response_model=dict)
async def get_status_analytics(
    current_user: dict = Depends(admin_checker),
    service: AnalyticsService = Depends(get_analytics_service)
):
    data = await service.get_status_analytics()
    return {"success": True, "data": data}

@router.get("/analytics/departments", response_model=dict)
async def get_departments_analytics(
    current_user: dict = Depends(admin_checker),
    service: AnalyticsService = Depends(get_analytics_service)
):
    data = await service.get_department_analytics()
    return {"success": True, "data": data}

@router.get("/analytics/locations", response_model=dict)
async def get_locations_analytics(
    current_user: dict = Depends(admin_checker),
    service: AnalyticsService = Depends(get_analytics_service)
):
    data = await service.get_location_analytics()
    return {"success": True, "data": data}

@router.get("/analytics/trends", response_model=dict)
async def get_trends_analytics(
    current_user: dict = Depends(admin_checker),
    service: AnalyticsService = Depends(get_analytics_service)
):
    data = await service.get_trend_analytics()
    return {"success": True, "data": data}
