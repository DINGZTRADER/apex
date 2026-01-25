"""
API v1 Router - Aggregates all API endpoints.
"""
from fastapi import APIRouter

from app.api.v1 import auth, tenants, dashboard, finance, students, payments

api_router = APIRouter()

# Include all routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(tenants.router, prefix="/tenants", tags=["Tenants"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(finance.router, prefix="/finance", tags=["Finance"])
api_router.include_router(students.router, prefix="/students", tags=["Students"])
api_router.include_router(payments.router, prefix="/payments", tags=["Payments"])
