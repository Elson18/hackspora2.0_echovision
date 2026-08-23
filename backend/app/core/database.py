import logging
from motor.motor_asyncio import AsyncIOMotorClient
from core.config import settings

logger = logging.getLogger(__name__)

class Database:
    client: AsyncIOMotorClient = None
    db = None

db_instance = Database()

def get_db():
    if db_instance.db is None:
        # Fallback initialization in case startup event hasn't run (e.g. during script runs)
        db_instance.client = AsyncIOMotorClient(settings.MONGODB_URI)
        db_instance.db = db_instance.client[settings.DATABASE_NAME]
    return db_instance.db

async def connect_to_mongo():
    logger.info("Connecting to MongoDB...")
    db_instance.client = AsyncIOMotorClient(settings.MONGODB_URI)
    db_instance.db = db_instance.client[settings.DATABASE_NAME]
    logger.info("Connected to MongoDB successfully.")
    await create_indexes()

async def close_mongo_connection():
    logger.info("Closing MongoDB connection...")
    if db_instance.client:
        db_instance.client.close()
    logger.info("MongoDB connection closed.")

async def create_indexes():
    logger.info("Creating database indexes...")
    db = get_db()
    
    # User indexes
    await db.users.create_index("email", unique=True)
    await db.users.create_index("phone")
    
    # Complaint indexes
    await db.complaints.create_index("complaint_id", unique=True)
    await db.complaints.create_index("citizen_id")
    await db.complaints.create_index("status")
    await db.complaints.create_index("category")
    await db.complaints.create_index("department_id")
    await db.complaints.create_index("assigned_officer_id")
    await db.complaints.create_index("created_at")
    # Geospatial index on complaint location
    # In MongoDB, geospatial index uses a GeoJSON point field format: e.g. location_geom: { type: "Point", coordinates: [lng, lat] }
    # Let's support indexing on "location_geom" to query with $near or $geoWithin
    await db.complaints.create_index([("location_geom", "2dsphere")])
    
    # Department indexes
    await db.departments.create_index("name", unique=True)
    
    # Notification indexes
    await db.notifications.create_index("user_id")
    await db.notifications.create_index("created_at")
    
    # Password Reset Token indexes
    await db.password_reset_tokens.create_index("user_id")
    await db.password_reset_tokens.create_index("token_hash", unique=True)
    await db.password_reset_tokens.create_index("expires_at", expireAfterSeconds=0)
    
    logger.info("Database indexes created successfully.")
