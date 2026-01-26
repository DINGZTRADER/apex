"""
APEX - OpenEduCat Education Management System
FastAPI Backend Entry Point
"""
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.api.v1.router import api_router
from app.core.redis import redis_manager


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifecycle manager."""
    # Startup
    try:
        from app.core.init_db import init_db
        await init_db()
    except Exception as e:
        print(f"DB Init failed: {e}")

    if settings.redis_url:
        await redis_manager.connect()
    yield
    # Shutdown
    if settings.redis_url:
        await redis_manager.disconnect()


app = FastAPI(
    title="APEX Education Management System",
    description="Modern, multi-tenant education management API built on OpenEduCat",
    version="1.0.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    default_response_class=JSONResponse,
    lifespan=lifespan,
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health_check() -> dict:
    """Health check endpoint with database verification."""
    from app.core.database import async_session
    from sqlalchemy import text
    
    db_status = "unknown"
    try:
        async with async_session() as session:
            await session.execute(text("SELECT 1"))
            db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
        
    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "service": "apex-backend",
        "database": db_status
    }
