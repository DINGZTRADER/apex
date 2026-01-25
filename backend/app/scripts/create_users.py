"""Create default users if they don't exist."""
import asyncio
import os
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


async def create_users():
    """Create default users if they don't exist."""
    
    admin_password = os.getenv("DEFAULT_ADMIN_PASSWORD", "admin123")
    finance_password = os.getenv("DEFAULT_FINANCE_PASSWORD", "finance123")
    student_password = os.getenv("DEFAULT_STUDENT_PASSWORD", "student123")
    
    engine = create_async_engine(get_async_database_url(settings.database_url), echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as db:
        # Get default tenant
        tenant_result = await db.execute(
            select(Tenant).where(Tenant.code == "default")
        )
        tenant = tenant_result.scalar_one_or_none()
        
        if not tenant:
            print("❌ Default tenant not found. Please run seed_db.py first.")
            return
        
        print(f"✅ Found tenant: {tenant.name} ({tenant.code})")
        
        # Check and create admin user
        admin_result = await db.execute(
            select(User).where(
                User.email == "admin@demo.edu",
                User.tenant_id == tenant.id
            )
        )
        admin_user = admin_result.scalar_one_or_none()
        
        if not admin_user:
            print("Creating admin user...")
            admin_user = User(
                tenant_id=tenant.id,
                email="admin@demo.edu",
                hashed_password=hash_password(admin_password),
                name="System Administrator",
                role="owner",
                is_active=True,
            )
            db.add(admin_user)
            print("✅ Admin user created: admin@demo.edu / admin123")
        else:
            print("✅ Admin user already exists: admin@demo.edu")
        
        # Check and create finance user
        finance_result = await db.execute(
            select(User).where(
                User.email == "finance@demo.edu",
                User.tenant_id == tenant.id
            )
        )
        finance_user = finance_result.scalar_one_or_none()
        
        if not finance_user:
            print("Creating finance user...")
            finance_user = User(
                tenant_id=tenant.id,
                email="finance@demo.edu",
                hashed_password=hash_password(finance_password),
                name="Finance Manager",
                role="finance",
                is_active=True,
            )
            db.add(finance_user)
            print("✅ Finance user created: finance@demo.edu / finance123")
        else:
            print("✅ Finance user already exists: finance@demo.edu")
        
        # Check and create student user
        student_result = await db.execute(
            select(User).where(
                User.email == "student@demo.edu",
                User.tenant_id == tenant.id
            )
        )
        student_user = student_result.scalar_one_or_none()
        
        if not student_user:
            print("Creating student user...")
            student_user = User(
                tenant_id=tenant.id,
                email="student@demo.edu",
                hashed_password=hash_password(student_password),
                name="John Doe",
                role="student",
                is_active=True,
            )
            db.add(student_user)
            print("✅ Student user created: student@demo.edu / student123")
        else:
            print("✅ Student user already exists: student@demo.edu")
        
        await db.commit()
        
        print("\n" + "="*50)
        print("✅ Users ready!")
        print("="*50)
        print("\nLogin credentials:")
        print("  Institution Code: default")
        print("  Admin:    admin@demo.edu / admin123")
        print("  Finance:  finance@demo.edu / finance123")
        print("  Student:  student@demo.edu / student123")
        print("="*50 + "\n")
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(create_users())
