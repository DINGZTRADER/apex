"""Test authentication."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select

from app.core.config import settings
from app.core.database import get_async_database_url
from app.core.security import verify_password, hash_password
from app.models.tenant import Tenant
from app.models.user import User
from app.services.auth import AuthService


async def test_auth():
    """Test authentication."""
    engine = create_async_engine(get_async_database_url(settings.database_url), echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession)
    
    async with async_session() as db:
        auth_service = AuthService(db)
        
        # Test password hashing
        test_password = "admin123"
        hashed = hash_password(test_password)
        print(f"Password hash test: {verify_password(test_password, hashed)}")
        
        # Get user
        tenant_result = await db.execute(
            select(Tenant).where(Tenant.code == "default")
        )
        tenant = tenant_result.scalar_one_or_none()
        
        if not tenant:
            print("❌ Tenant not found")
            return
        
        user_result = await db.execute(
            select(User).where(
                User.email == "admin@demo.edu",
                User.tenant_id == tenant.id
            )
        )
        user = user_result.scalar_one_or_none()
        
        if not user:
            print("❌ User not found")
            return
        
        print(f"✅ User found: {user.email}")
        print(f"   Role: {user.role}")
        print(f"   Active: {user.is_active}")
        print(f"   Hashed password length: {len(user.hashed_password)}")
        
        # Test password verification
        password_match = verify_password("admin123", user.hashed_password)
        print(f"   Password 'admin123' matches: {password_match}")
        
        # Test authentication service
        authenticated_user = await auth_service.authenticate(
            email="admin@demo.edu",
            password="admin123",
            tenant_code="default"
        )
        
        if authenticated_user:
            print(f"✅ Authentication successful!")
        else:
            print(f"❌ Authentication failed!")
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_auth())
