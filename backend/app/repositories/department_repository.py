from bson import ObjectId
from datetime import datetime
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from models.department import DepartmentDB

class DepartmentRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.departments

    async def get_by_name(self, name: str) -> Optional[dict]:
        return await self.collection.find_one({"name": name})

    async def get_by_id(self, dept_id: str) -> Optional[dict]:
        try:
            return await self.collection.find_one({"_id": ObjectId(dept_id)})
        except Exception:
            return None

    async def create(self, dept_in: DepartmentDB) -> dict:
        dept_dict = dept_in.model_dump()
        result = await self.collection.insert_one(dept_dict)
        dept_dict["_id"] = result.inserted_id
        return dept_dict

    async def update(self, dept_id: str, name: Optional[str] = None, description: Optional[str] = None) -> Optional[dict]:
        update_data = {}
        if name is not None:
            update_data["name"] = name
        if description is not None:
            update_data["description"] = description
        
        if not update_data:
            return await self.get_by_id(dept_id)
            
        update_data["updated_at"] = datetime.utcnow()
        try:
            result = await self.collection.find_one_and_update(
                {"_id": ObjectId(dept_id)},
                {"$set": update_data},
                return_document=True
            )
            return result
        except Exception:
            return None

    async def delete(self, dept_id: str) -> bool:
        try:
            result = await self.collection.delete_one({"_id": ObjectId(dept_id)})
            return result.deleted_count > 0
        except Exception:
            return False

    async def list_all(self) -> List[dict]:
        cursor = self.collection.find({})
        return await cursor.to_list(length=100)
