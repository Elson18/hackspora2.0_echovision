from bson import ObjectId
from datetime import datetime
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from models.user import UserDB

class UserRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.users

    async def get_by_email(self, email: str) -> Optional[dict]:
        return await self.collection.find_one({"email": email.lower()})

    async def get_by_id(self, user_id: str) -> Optional[dict]:
        try:
            return await self.collection.find_one({"_id": ObjectId(user_id)})
        except Exception:
            return None

    async def create(self, user_in: UserDB) -> dict:
        user_dict = user_in.model_dump()
        user_dict["email"] = user_dict["email"].lower()
        result = await self.collection.insert_one(user_dict)
        user_dict["_id"] = result.inserted_id
        return user_dict

    async def update(self, user_id: str, update_data: dict) -> Optional[dict]:
        update_data["updated_at"] = datetime.utcnow()
        try:
            result = await self.collection.find_one_and_update(
                {"_id": ObjectId(user_id)},
                {"$set": update_data},
                return_document=True
            )
            return result
        except Exception:
            return None

    async def list_by_role(self, role: str, department_id: Optional[str] = None) -> List[dict]:
        query = {"role": role}
        if department_id:
            query["department_id"] = department_id
        cursor = self.collection.find(query)
        return await cursor.to_list(length=100)

    async def list_all(self) -> List[dict]:
        cursor = self.collection.find({})
        return await cursor.to_list(length=1000)
