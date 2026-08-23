from bson import ObjectId
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from models.password_reset_token import PasswordResetTokenDB

class TokenRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.password_reset_tokens

    async def create(self, token_in: PasswordResetTokenDB) -> dict:
        doc = token_in.model_dump()
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def find_by_hash(self, token_hash: str) -> Optional[dict]:
        return await self.collection.find_one({"token_hash": token_hash})

    async def mark_as_used(self, token_id: str) -> bool:
        result = await self.collection.update_one(
            {"_id": ObjectId(token_id) if isinstance(token_id, str) else token_id},
            {"$set": {"used": True}}
        )
        return result.modified_count > 0

    async def invalidate_all_for_user(self, user_id: str):
        # Mark all previous reset tokens for this user as used
        await self.collection.update_many(
            {"user_id": user_id, "used": False},
            {"$set": {"used": True}}
        )
