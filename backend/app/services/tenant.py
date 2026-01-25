"""
Tenant service for multi-tenant management.
"""
from typing import Any, List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.tenant import Tenant, TenantSetting, TenantTheme, TenantFeature


class TenantService:
    """Service for tenant management operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self) -> List[Tenant]:
        """Get all tenants."""
        result = await self.db.execute(select(Tenant))
        return list(result.scalars().all())

    async def get_by_id(self, tenant_id: UUID) -> Optional[Tenant]:
        """Get tenant by ID."""
        result = await self.db.execute(
            select(Tenant).where(Tenant.id == tenant_id)
        )
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Optional[Tenant]:
        """Get tenant by code."""
        result = await self.db.execute(
            select(Tenant).where(Tenant.code == code)
        )
        return result.scalar_one_or_none()

    async def create(self, data: Any) -> Tenant:
        """Create a new tenant."""
        tenant = Tenant(
            name=data.name,
            code=data.code,
            timezone=data.timezone,
            currency=data.currency,
            status="active",
        )
        self.db.add(tenant)
        
        # Create default theme
        theme = TenantTheme(tenant_id=tenant.id)
        self.db.add(theme)
        
        # Create default features
        default_features = [
            "dashboard",
            "finance",
            "students",
            "portal",
            "reports",
        ]
        for feature_key in default_features:
            feature = TenantFeature(
                tenant_id=tenant.id,
                feature_key=feature_key,
                enabled=True,
            )
            self.db.add(feature)
        
        await self.db.commit()
        await self.db.refresh(tenant)
        return tenant

    async def update(self, tenant_id: UUID, data: Any) -> Optional[Tenant]:
        """Update tenant."""
        tenant = await self.get_by_id(tenant_id)
        if not tenant:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(tenant, field, value)
        
        await self.db.commit()
        await self.db.refresh(tenant)
        return tenant

    # Theme operations
    async def get_theme(self, tenant_id: UUID) -> Optional[TenantTheme]:
        """Get tenant theme."""
        result = await self.db.execute(
            select(TenantTheme).where(TenantTheme.tenant_id == tenant_id)
        )
        return result.scalar_one_or_none()

    async def update_theme(self, tenant_id: UUID, data: Any) -> TenantTheme:
        """Update tenant theme."""
        theme = await self.get_theme(tenant_id)
        if not theme:
            theme = TenantTheme(tenant_id=tenant_id)
            self.db.add(theme)
        
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(theme, field, value)
        
        await self.db.commit()
        await self.db.refresh(theme)
        return theme

    # Feature flags
    async def get_features(self, tenant_id: UUID) -> List[dict]:
        """Get all feature flags for tenant."""
        result = await self.db.execute(
            select(TenantFeature).where(TenantFeature.tenant_id == tenant_id)
        )
        features = result.scalars().all()
        return [
            {"feature_key": f.feature_key, "enabled": f.enabled}
            for f in features
        ]

    async def set_feature(
        self,
        tenant_id: UUID,
        feature_key: str,
        enabled: bool,
    ) -> None:
        """Set feature flag."""
        result = await self.db.execute(
            select(TenantFeature).where(
                TenantFeature.tenant_id == tenant_id,
                TenantFeature.feature_key == feature_key,
            )
        )
        feature = result.scalar_one_or_none()
        
        if feature:
            feature.enabled = enabled
        else:
            feature = TenantFeature(
                tenant_id=tenant_id,
                feature_key=feature_key,
                enabled=enabled,
            )
            self.db.add(feature)
        
        await self.db.commit()

    async def is_feature_enabled(
        self,
        tenant_id: UUID,
        feature_key: str,
    ) -> bool:
        """Check if feature is enabled for tenant."""
        result = await self.db.execute(
            select(TenantFeature).where(
                TenantFeature.tenant_id == tenant_id,
                TenantFeature.feature_key == feature_key,
            )
        )
        feature = result.scalar_one_or_none()
        return feature.enabled if feature else False

    # Settings
    async def get_setting(
        self,
        tenant_id: UUID,
        key: str,
    ) -> Optional[dict]:
        """Get tenant setting by key."""
        result = await self.db.execute(
            select(TenantSetting).where(
                TenantSetting.tenant_id == tenant_id,
                TenantSetting.key == key,
            )
        )
        setting = result.scalar_one_or_none()
        return setting.value_json if setting else None

    async def set_setting(
        self,
        tenant_id: UUID,
        key: str,
        value: dict,
    ) -> None:
        """Set tenant setting."""
        result = await self.db.execute(
            select(TenantSetting).where(
                TenantSetting.tenant_id == tenant_id,
                TenantSetting.key == key,
            )
        )
        setting = result.scalar_one_or_none()
        
        if setting:
            setting.value_json = value
        else:
            setting = TenantSetting(
                tenant_id=tenant_id,
                key=key,
                value_json=value,
            )
            self.db.add(setting)
        
        await self.db.commit()


async def get_tenant_service() -> TenantService:
    """Dependency to get tenant service."""
    from app.core.database import async_session
    async with async_session() as session:
        yield TenantService(session)
