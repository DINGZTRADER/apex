"""
Authentication service.
"""
from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_password, hash_password
from app.models.user import User
from app.models.tenant import Tenant


class AuthService:
    """Authentication service for user management."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def authenticate(
        self,
        email: str,
        password: str,
        tenant_code: str,
    ) -> Optional[User]:
        """
        Authenticate user by email, password, and tenant.
        
        Returns user if credentials are valid, None otherwise.
        """
        # First get tenant by code
        tenant_result = await self.db.execute(
            select(Tenant).where(Tenant.code == tenant_code)
        )
        tenant = tenant_result.scalar_one_or_none()
        if not tenant:
            return None

        # Get user by email and tenant
        result = await self.db.execute(
            select(User).where(
                User.email == email,
                User.tenant_id == tenant.id,
                User.is_active == True,
            )
        )
        user = result.scalar_one_or_none()
        if not user:
            return None

        # Verify password
        if not verify_password(password, user.hashed_password):
            return None

        # Update last login
        user.last_login = datetime.utcnow()
        await self.db.commit()

        return user

    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        result = await self.db.execute(
            select(User).where(User.id == UUID(user_id))
        )
        return result.scalar_one_or_none()

    async def get_user_by_email(
        self,
        email: str,
        tenant_id: UUID,
    ) -> Optional[User]:
        """Get user by email within a tenant."""
        result = await self.db.execute(
            select(User).where(
                User.email == email,
                User.tenant_id == tenant_id,
            )
        )
        return result.scalar_one_or_none()

    async def create_user(
        self,
        tenant_id: UUID,
        email: str,
        password: str,
        name: str,
        role: str = "user",
    ) -> User:
        """Create a new user."""
        user = User(
            tenant_id=tenant_id,
            email=email,
            hashed_password=hash_password(password),
            name=name,
            role=role,
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user


from fastapi import Depends

def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    """Dependency to get auth service."""
    return AuthService(db)
