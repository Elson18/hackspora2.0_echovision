import asyncio
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import settings

# Override database name to test database
settings.DATABASE_NAME = "citizen_complaint_portal_test"
settings.AI_API_KEY = "mock-key"

from app.main import app
from app.core.database import get_db, connect_to_mongo

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db():
    # Setup test indexes and tables
    await connect_to_mongo()
    db = get_db()
    
    # Clean database before testing
    await db.users.delete_many({})
    await db.complaints.delete_many({})
    await db.departments.delete_many({})
    await db.notifications.delete_many({})
    await db.comments.delete_many({})
    await db.counters.delete_many({})
    
    # Initialize counter
    import datetime
    year = datetime.datetime.now().year
    await db.counters.insert_one({"_id": f"complaints_{year}", "seq": 0})
    
    # Create indexes
    from app.core.database import create_indexes
    await create_indexes()
    
    yield db
    
    # Cleanup after session
    await db.client.drop_database("citizen_complaint_portal_test")
    db.client.close()

@pytest.fixture(autouse=True)
def reset_db_loop_each_test():
    from app.core.database import db_instance
    from motor.motor_asyncio import AsyncIOMotorClient
    # Re-initialize database client to bind to the current test's event loop
    db_instance.client = AsyncIOMotorClient(settings.MONGODB_URI)
    db_instance.db = db_instance.client[settings.DATABASE_NAME]

@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
