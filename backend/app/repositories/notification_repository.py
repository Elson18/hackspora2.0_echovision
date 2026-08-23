from bson import ObjectId
from datetime import datetime
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from models.notification import NotificationDB

class NotificationRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.notifications

    async def create(self, notif_in: NotificationDB) -> dict:
        notif_dict = notif_in.model_dump()
        result = await self.collection.insert_one(notif_dict)
        notif_dict["_id"] = result.inserted_id
        return notif_dict

    async def list_for_user(self, user_id: str, limit: int = 50) -> List[dict]:
        cursor = self.collection.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
        return await cursor.to_list(length=limit)

    async def mark_as_read(self, notif_id: str, user_id: str) -> bool:
        try:
            res = await self.collection.update_one(
                {"_id": ObjectId(notif_id), "user_id": user_id},
                {"$set": {"is_read": True}}
            )
            return res.modified_count > 0
        except Exception:
            return False
