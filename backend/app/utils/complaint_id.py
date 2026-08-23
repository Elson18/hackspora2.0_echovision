import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase

async def generate_complaint_id(db: AsyncIOMotorDatabase) -> str:
    year = datetime.datetime.now().year
    counter_id = f"complaints_{year}"
    
    # Atomically increment the sequence counter for the current year
    counter = await db.counters.find_one_and_update(
        {"_id": counter_id},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True
    )
    
    seq_number = counter["seq"]
    # Formats as CIV-YYYY-000001
    return f"CIV-{year}-{seq_number:06d}"
