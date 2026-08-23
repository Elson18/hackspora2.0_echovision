import asyncio
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from core.config import settings
from core.security import get_password_hash
from core.database import connect_to_mongo, create_indexes, get_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("db_seeder")

DEPARTMENTS = [
    {"name": "Road Maintenance", "description": "Maintenance and repairs of public roads and pavements."},
    {"name": "Electrical", "description": "Streetlights and electrical grid maintenance."},
    {"name": "Water Supply", "description": "Pipes, water supply, and clean drinking water management."},
    {"name": "Sanitation", "description": "Hygiene, public toilets, and cleanup operations."},
    {"name": "Drainage", "description": "Sewage lines and stormwater drain blockages."},
    {"name": "Traffic", "description": "Traffic lights, signals, and road sign repairs."},
    {"name": "Public Safety", "description": "General hazard remediation and public security."},
    {"name": "Parks", "description": "Maintenance of public parks, play areas, and trees."},
    {"name": "Waste Management", "description": "Garbage pickup, dump control, and recycling."}
]

async def seed():
    logger.info("Initializing seeding process...")
    # Initialize connection
    await connect_to_mongo()
    db = get_db()
    
    # 1. Seed Departments
    seeded_departments = {}
    logger.info("Seeding departments...")
    for dept_data in DEPARTMENTS:
        existing = await db.departments.find_one({"name": dept_data["name"]})
        if not existing:
            res = await db.departments.insert_one({
                "name": dept_data["name"],
                "description": dept_data["description"],
                "created_at": db.client.start_session() and None or datetime_now(),
                "updated_at": datetime_now()
            })
            logger.info(f"Seeded department: {dept_data['name']}")
            seeded_departments[dept_data["name"]] = str(res.inserted_id)
        else:
            logger.info(f"Department {dept_data['name']} already exists.")
            seeded_departments[dept_data["name"]] = str(existing["_id"])

    # 2. Seed Demo Users
    logger.info("Seeding users...")
    
    # Hashed demo password
    demo_password_hash = get_password_hash("password123")
    
    demo_users = [
        {
            "full_name": "Portal Administrator",
            "email": "admin@example.com",
            "phone": "+12345678901",
            "password_hash": demo_password_hash,
            "role": "ADMIN",
            "preferred_language": "en",
            "is_active": True,
            "created_at": datetime_now(),
            "updated_at": datetime_now()
        },
        {
            "full_name": "Officer Rajesh",
            "email": "officer@example.com",
            "phone": "+12345678902",
            "password_hash": demo_password_hash,
            "role": "OFFICER",
            "department_id": seeded_departments["Road Maintenance"], # Map to Road Maintenance
            "preferred_language": "ta",
            "is_active": True,
            "created_at": datetime_now(),
            "updated_at": datetime_now()
        },
        {
            "full_name": "Citizen Elson",
            "email": "citizen@example.com",
            "phone": "+12345678903",
            "password_hash": demo_password_hash,
            "role": "CITIZEN",
            "preferred_language": "en",
            "address": "123 Gandhipuram Street, Coimbatore",
            "is_active": True,
            "created_at": datetime_now(),
            "updated_at": datetime_now()
        },
        {
            "full_name": "Super System Admin",
            "email": "superadmin@example.com",
            "phone": "+12345678904",
            "password_hash": demo_password_hash,
            "role": "SUPER_ADMIN",
            "preferred_language": "en",
            "is_active": True,
            "created_at": datetime_now(),
            "updated_at": datetime_now()
        }
    ]
    
    for user_data in demo_users:
        existing = await db.users.find_one({"email": user_data["email"]})
        if not existing:
            await db.users.insert_one(user_data)
            logger.info(f"Seeded user: {user_data['full_name']} ({user_data['role']})")
        else:
            logger.info(f"User {user_data['email']} already exists.")
            
    # Initialize Counters
    # Seed complaint counter
    year = datetime_now().year
    counter_id = f"complaints_{year}"
    counter_exists = await db.counters.find_one({"_id": counter_id})
    if not counter_exists:
        await db.counters.insert_one({"_id": counter_id, "seq": 0})
        logger.info(f"Seeded counters for complaints_{year}")
        
    logger.info("Database seeding completed successfully.")
    db.client.close()

def datetime_now():
    from datetime import datetime
    return datetime.utcnow()

if __name__ == "__main__":
    asyncio.run(seed())
