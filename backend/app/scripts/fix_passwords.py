"""Fix user passwords."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select

from app.core.config import settings
from app.core.database import get_async_database_url
from app.core.security import hash_password
from app.models.tenant import Tenant
from app.models.user import User


async def fix_passwords():
    """Update user passwords with correct hashes."""
    engine = create_async_engine(get_async_database_url(settings.database_url), echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession)
    
    async with async_session() as db:
        tenant_result = await db.execute(
            select(Tenant).where(Tenant.code == "default")
        )
        tenant = tenant_result.scalar_one_or_none()
        
        if not tenant:
            print("❌ Tenant not found")
            return
        
        # Update admin user
        admin_result = await db.execute(
            select(User).where(
                User.email == "admin@demo.edu",
                User.tenant_id == tenant.id
            )
        )
        admin_user = admin_result.scalar_one_or_none()
        if admin_user:
            admin_user.hashed_password = hash_password("admin123")
            print("✅ Updated admin password")
        
        # Update finance user
        finance_result = await db.execute(
            select(User).where(
                User.email == "finance@demo.edu",
                User.tenant_id == tenant.id
            )
        )
        finance_user = finance_result.scalar_one_or_none()
        if finance_user:
            finance_user.hashed_password = hash_password("finance123")
            print("✅ Updated finance password")
        
        # Update student user
        student_result = await db.execute(
            select(User).where(
                User.email == "student@demo.edu",
                User.tenant_id == tenant.id
            )
        )
        student_user = student_result.scalar_one_or_none()
        if student_user:
            student_user.hashed_password = hash_password("student123")
            print("✅ Updated student password")
        
        await db.commit()
        print("\n✅ All passwords updated successfully!")
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(fix_passwords())
