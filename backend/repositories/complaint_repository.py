from bson import ObjectId
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from motor.motor_asyncio import AsyncIOMotorDatabase
from models.complaint import ComplaintDB

class ComplaintRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.collection = db.complaints
        self.comments_collection = db.comments

    async def get_by_id(self, complaint_id_str: str) -> Optional[dict]:
        # Tries to find by human readable complaint_id first, then MongoDB ObjectId
        res = await self.collection.find_one({"complaint_id": complaint_id_str})
        if res:
            return res
        try:
            return await self.collection.find_one({"_id": ObjectId(complaint_id_str)})
        except Exception:
            return None

    async def get_by_mongodb_id(self, mongo_id: str) -> Optional[dict]:
        try:
            return await self.collection.find_one({"_id": ObjectId(mongo_id)})
        except Exception:
            return None

    async def create(self, complaint_in: ComplaintDB) -> dict:
        complaint_dict = complaint_in.model_dump()
        result = await self.collection.insert_one(complaint_dict)
        complaint_dict["_id"] = result.inserted_id
        return complaint_dict

    async def update(self, identifier: str, update_data: dict, changer_id: str, note: Optional[str] = None) -> Optional[dict]:
        update_data["updated_at"] = datetime.utcnow()
        
        # If status is changing, insert a history record
        status_history_entry = None
        if "status" in update_data:
            status_history_entry = {
                "status": update_data["status"],
                "changed_by": changer_id,
                "note": note,
                "timestamp": datetime.utcnow()
            }
        
        query = {"complaint_id": identifier}
        try:
            if not ObjectId.is_valid(identifier):
                pass
            else:
                query = {"$or": [{"complaint_id": identifier}, {"_id": ObjectId(identifier)}]}
        except Exception:
            pass

        update_query = {"$set": update_data}
        if status_history_entry:
            update_query["$push"] = {"history": status_history_entry}

        result = await self.collection.find_one_and_update(
            query,
            update_query,
            return_document=True
        )
        return result

    async def list_citizen_complaints(self, citizen_id: str, limit: int = 50, skip: int = 0) -> List[dict]:
        cursor = self.collection.find({"citizen_id": citizen_id}).sort("created_at", -1).skip(skip).limit(limit)
        return await cursor.to_list(length=limit)

    async def list_officer_complaints(self, officer_id: str, limit: int = 50, skip: int = 0) -> List[dict]:
        cursor = self.collection.find({"assigned_officer_id": officer_id}).sort("created_at", -1).skip(skip).limit(limit)
        return await cursor.to_list(length=limit)

    async def list_filtered(
        self,
        status: Optional[str] = None,
        category: Optional[str] = None,
        department_id: Optional[str] = None,
        severity: Optional[str] = None,
        district: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
        skip: int = 0
    ) -> List[dict]:
        query = {}
        if status:
            query["status"] = status
        if category:
            query["category"] = category
        if department_id:
            query["department_id"] = department_id
        if severity:
            query["severity"] = severity
        if district:
            query["location.district"] = district
            
        if start_date or end_date:
            date_query = {}
            if start_date:
                date_query["$gte"] = start_date
            if end_date:
                date_query["$lte"] = end_date
            query["created_at"] = date_query

        cursor = self.collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
        return await cursor.to_list(length=limit)

    async def find_nearby_complaints(self, lng: float, lat: float, max_distance_meters: float, category: Optional[str] = None) -> List[dict]:
        query = {
            "location_geom": {
                "$nearSphere": {
                    "$geometry": {
                        "type": "Point",
                        "coordinates": [lng, lat]
                    },
                    "$maxDistance": max_distance_meters
                }
            }
        }
        if category:
            query["category"] = category
            
        # Get up to 10 complaints nearby
        cursor = self.collection.find(query).limit(10)
        return await cursor.to_list(length=10)

    # Comments APIs
    async def add_comment(self, complaint_id_str: str, user_id: str, user_name: str, user_role: str, text: str) -> dict:
        comment_doc = {
            "complaint_id": complaint_id_str,
            "user_id": user_id,
            "user_name": user_name,
            "user_role": user_role,
            "comment": text,
            "created_at": datetime.utcnow()
        }
        res = await self.comments_collection.insert_one(comment_doc)
        comment_doc["_id"] = res.inserted_id
        return comment_doc

    async def list_comments(self, complaint_id_str: str) -> List[dict]:
        cursor = self.comments_collection.find({"complaint_id": complaint_id_str}).sort("created_at", 1)
        return await cursor.to_list(length=100)

    # Map endpoint
    async def list_for_map(self) -> List[dict]:
        # Only fetch lightweight fields
        cursor = self.collection.find(
            {},
            {
                "complaint_id": 1,
                "location.latitude": 1,
                "location.longitude": 1,
                "category": 1,
                "severity": 1,
                "status": 1,
                "_id": 0
            }
        )
        items = []
        async for doc in cursor:
            # Flatten map output schema
            items.append({
                "complaint_id": doc["complaint_id"],
                "latitude": doc["location"]["latitude"],
                "longitude": doc["location"]["longitude"],
                "category": doc["category"],
                "severity": doc["severity"],
                "status": doc["status"]
            })
        return items

    # Metrics queries
    async def get_dashboard_metrics(self) -> dict:
        total = await self.collection.count_documents({})
        submitted = await self.collection.count_documents({"status": "SUBMITTED"})
        under_review = await self.collection.count_documents({"status": "UNDER_REVIEW"})
        in_progress = await self.collection.count_documents({"status": "IN_PROGRESS"})
        resolved = await self.collection.count_documents({"status": "RESOLVED"})
        critical = await self.collection.count_documents({"severity": "CRITICAL"})
        
        # Calculate average resolution time (resolved_at - created_at)
        pipeline = [
            {"$match": {"status": "RESOLVED", "resolved_at": {"$ne": None}}},
            {"$project": {
                "diff": {"$subtract": ["$resolved_at", "$created_at"]}
            }},
            {"$group": {
                "_id": None,
                "avg_diff": {"$avg": "$diff"}
            }}
        ]
        avg_res_hours = 0.0
        async for res in self.collection.aggregate(pipeline):
            if res.get("avg_diff"):
                # convert ms to hours
                avg_res_hours = res["avg_diff"] / (1000 * 60 * 60)
                
        return {
            "total_complaints": total,
            "submitted": submitted,
            "under_review": under_review,
            "in_progress": in_progress,
            "resolved": resolved,
            "critical": critical,
            "average_resolution_time_hours": round(avg_res_hours, 2)
        }

    async def get_category_analytics(self) -> List[dict]:
        pipeline = [
            {"$group": {
                "_id": "$category",
                "count": {"$sum": 1},
                "resolved": {"$sum": {"$cond": [{"$eq": ["$status", "RESOLVED"]}, 1, 0]}}
            }},
            {"$project": {
                "category": "$_id",
                "count": 1,
                "resolved": 1,
                "_id": 0
            }}
        ]
        cursor = self.collection.aggregate(pipeline)
        return await cursor.to_list(length=100)

    async def get_status_analytics(self) -> List[dict]:
        pipeline = [
            {"$group": {
                "_id": "$status",
                "count": {"$sum": 1}
            }},
            {"$project": {
                "status": "$_id",
                "count": 1,
                "_id": 0
            }}
        ]
        cursor = self.collection.aggregate(pipeline)
        return await cursor.to_list(length=100)

    async def get_department_analytics(self) -> List[dict]:
        # Aggregate complaints grouped by department_id
        # Note: we need to lookup department name
        pipeline = [
            {"$group": {
                "_id": "$department_id",
                "count": {"$sum": 1},
                "resolved": {"$sum": {"$cond": [{"$eq": ["$status", "RESOLVED"]}, 1, 0]}}
            }},
            # Join with departments collection to resolve names
            {"$addFields": {
                "dept_obj_id": {
                    "$cond": [
                        {"$and": [{"$ne": ["$_id", None]}, {"$ne": ["$_id", ""]}]},
                        {"$toObjectId": "$_id"},
                        None
                    ]
                }
            }},
            {"$lookup": {
                "from": "departments",
                "localField": "dept_obj_id",
                "foreignField": "_id",
                "as": "dept"
            }},
            {"$project": {
                "department_name": {"$ifNull": [{"$arrayElemAt": ["$dept.name", 0]}, "Unassigned"]},
                "count": 1,
                "resolved": 1,
                "_id": 0
            }}
        ]
        cursor = self.collection.aggregate(pipeline)
        return await cursor.to_list(length=100)

    async def get_location_analytics(self) -> List[dict]:
        pipeline = [
            {"$group": {
                "_id": {
                    "city": {"$ifNull": ["$location.city", "Unknown"]},
                    "district": {"$ifNull": ["$location.district", "Unknown"]}
                },
                "count": {"$sum": 1}
            }},
            {"$project": {
                "city": "$_id.city",
                "district": "$_id.district",
                "count": 1,
                "_id": 0
            }}
        ]
        cursor = self.collection.aggregate(pipeline)
        return await cursor.to_list(length=100)

    async def get_trend_analytics(self) -> List[dict]:
        # Group by day for the last 30 days
        start_date = datetime.utcnow() - timedelta(days=30)
        pipeline = [
            {"$match": {"created_at": {"$gte": start_date}}},
            {"$project": {
                "date": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}}
            }},
            {"$group": {
                "_id": "$date",
                "count": {"$sum": 1}
            }},
            {"$sort": {"_id": 1}},
            {"$project": {
                "date": "$_id",
                "count": 1,
                "_id": 0
            }}
        ]
        cursor = self.collection.aggregate(pipeline)
        return await cursor.to_list(length=100)
