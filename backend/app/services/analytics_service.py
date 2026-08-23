from typing import List, Dict, Any
from repositories.complaint_repository import ComplaintRepository

class AnalyticsService:
    def __init__(self, complaint_repo: ComplaintRepository):
        self.complaint_repo = complaint_repo

    async def get_dashboard_metrics(self) -> Dict[str, Any]:
        return await self.complaint_repo.get_dashboard_metrics()

    async def get_category_analytics(self) -> List[Dict[str, Any]]:
        return await self.complaint_repo.get_category_analytics()

    async def get_status_analytics(self) -> List[Dict[str, Any]]:
        return await self.complaint_repo.get_status_analytics()

    async def get_department_analytics(self) -> List[Dict[str, Any]]:
        return await self.complaint_repo.get_department_analytics()

    async def get_location_analytics(self) -> List[Dict[str, Any]]:
        return await self.complaint_repo.get_location_analytics()

    async def get_trend_analytics(self) -> List[Dict[str, Any]]:
        return await self.complaint_repo.get_trend_analytics()
