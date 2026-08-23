import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from core.config import settings
from core.database import connect_to_mongo, close_mongo_connection
from core.exceptions import setup_exception_handlers

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Ensure uploads directory exists
os.makedirs("uploads", exist_ok=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to database
    await connect_to_mongo()
    yield
    # Shutdown: Close database connection
    await close_mongo_connection()

app = FastAPI(
    title="AI-Powered Citizen Complaint Portal",
    description="Production-ready FastAPI backend for citizen complaint registration, tracking, AI classification, duplicate detection, and department management.",
    version="1.0.0",
    lifespan=lifespan
)

# Set CORS middleware
origins = settings.cors_origins_list
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup custom exception handlers
setup_exception_handlers(app)

# Mount local uploads static directory
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include Versioned Routers
from api.auth import router as auth_router
from api.chatbot import router as chatbot_router
from api.complaints import router as complaints_router
from api.feedback import router as feedback_router
from api.departments import router as departments_router
from api.officers import router as officers_router
from api.admin import router as admin_router
from api.notifications import router as notifications_router
from api.ai import router as ai_router
from api.location import router as location_router
from api.users import router as users_router

api_v1_prefix = "/api/v1"

app.include_router(auth_router, prefix=api_v1_prefix)
app.include_router(chatbot_router, prefix=api_v1_prefix)
app.include_router(feedback_router, prefix=api_v1_prefix) # Mounts under complaints
app.include_router(complaints_router, prefix=api_v1_prefix)
app.include_router(departments_router, prefix=api_v1_prefix)
app.include_router(officers_router, prefix=api_v1_prefix)
app.include_router(admin_router, prefix=api_v1_prefix)
app.include_router(notifications_router, prefix=api_v1_prefix)
app.include_router(ai_router, prefix=api_v1_prefix)
app.include_router(location_router, prefix=api_v1_prefix)
app.include_router(users_router, prefix=api_v1_prefix)

@app.get("/")
async def root():
    return {
        "success": True,
        "data": {
            "message": "AI-Powered Citizen Complaint Portal API is active.",
            "docs": "/docs",
            "version": "1.0.0"
        }
    }
