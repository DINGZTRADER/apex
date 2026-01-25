"""
Database initialization script.
Authenticates, creates tables, and seeds initial data.
"""
import asyncio
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_factory, engine, Base
from app.models import feature, tenant, user  # Import all models to ensure they are registered
from app.core.security import get_password_hash

logger = logging.getLogger(__name__)


async def init_db() -> None:
    """Initialize database with tables and seed data."""
    async with engine.begin() as conn:
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as session:
        # Check if default tenant exists
        query = await session.execute(
            tenant.Tenant.__table__.select().where(tenant.Tenant.code == "default")
        )
        existing_tenant = query.first()

        if not existing_tenant:
            logger.info("Seeding initial data...")
            
            # Create Default Tenant
            default_tenant = tenant.Tenant(
                name="APEX Demo University",
                code="default",
                currency="UGX",
                status="active"
            )
            session.add(default_tenant)
            await session.flush()  # to get ID

            # Create Admin User
            admin_user = user.User(
                email="admin@apex.edu",
                hashed_password=get_password_hash("admin"),
                name="System Administrator",
                role="admin",
                tenant_id=default_tenant.id,
                is_active=True,
                is_verified=True
            )
            session.add(admin_user)
            
            await session.commit()
            logger.info("Database seeded successfully.")
            logger.info("Default Admin: admin@apex.edu / admin")
        else:
            logger.info("Database already initialized.")


if __name__ == "__main__":
    asyncio.run(init_db())
