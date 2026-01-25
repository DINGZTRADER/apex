"""
Tenant management API endpoints.
"""
from typing import Annotated, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.api.v1.deps import get_current_admin_user, CurrentUser
from app.services.tenant import TenantService, get_tenant_service

router = APIRouter()


class TenantBase(BaseModel):
    """Base tenant schema."""
    name: str
    code: str
    timezone: str = "UTC"
    currency: str = "UGX"


class TenantCreate(TenantBase):
    """Create tenant request."""
    pass


class TenantUpdate(BaseModel):
    """Update tenant request."""
    name: Optional[str] = None
    timezone: Optional[str] = None
    currency: Optional[str] = None
    status: Optional[str] = None


class TenantResponse(TenantBase):
    """Tenant response."""
    id: UUID
    status: str

    class Config:
        from_attributes = True


class TenantTheme(BaseModel):
    """Tenant theme/branding."""
    logo_url: Optional[str] = None
    primary_color: str = "#3B82F6"
    secondary_color: str = "#1E40AF"
    font_family: str = "Inter, sans-serif"
    login_background_url: Optional[str] = None


class TenantSettings(BaseModel):
    """Key-value tenant settings."""
    key: str
    value: dict


class FeatureFlag(BaseModel):
    """Feature flag toggle."""
    feature_key: str
    enabled: bool


@router.get("", response_model=List[TenantResponse])
async def list_tenants(
    current_user: Annotated[CurrentUser, Depends(get_current_admin_user)],
    tenant_service: Annotated[TenantService, Depends(get_tenant_service)],
) -> List[TenantResponse]:
    """List all tenants (admin only)."""
    tenants = await tenant_service.get_all()
    return [TenantResponse.model_validate(t) for t in tenants]


@router.post("", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
async def create_tenant(
    tenant: TenantCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_admin_user)],
    tenant_service: Annotated[TenantService, Depends(get_tenant_service)],
) -> TenantResponse:
    """Create a new tenant (admin only)."""
    existing = await tenant_service.get_by_code(tenant.code)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Tenant with code '{tenant.code}' already exists",
        )
    new_tenant = await tenant_service.create(tenant)
    return TenantResponse.model_validate(new_tenant)


@router.get("/{tenant_id}", response_model=TenantResponse)
async def get_tenant(
    tenant_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_admin_user)],
    tenant_service: Annotated[TenantService, Depends(get_tenant_service)],
) -> TenantResponse:
    """Get tenant by ID (admin only)."""
    tenant = await tenant_service.get_by_id(tenant_id)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found",
        )
    return TenantResponse.model_validate(tenant)


@router.patch("/{tenant_id}", response_model=TenantResponse)
async def update_tenant(
    tenant_id: UUID,
    tenant_update: TenantUpdate,
    current_user: Annotated[CurrentUser, Depends(get_current_admin_user)],
    tenant_service: Annotated[TenantService, Depends(get_tenant_service)],
) -> TenantResponse:
    """Update tenant (admin only)."""
    tenant = await tenant_service.update(tenant_id, tenant_update)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found",
        )
    return TenantResponse.model_validate(tenant)


# Theme endpoints
@router.get("/{tenant_id}/theme", response_model=TenantTheme)
async def get_tenant_theme(
    tenant_id: UUID,
    tenant_service: Annotated[TenantService, Depends(get_tenant_service)],
) -> TenantTheme:
    """Get tenant theme/branding (public)."""
    theme = await tenant_service.get_theme(tenant_id)
    return TenantTheme.model_validate(theme) if theme else TenantTheme()


@router.put("/{tenant_id}/theme", response_model=TenantTheme)
async def update_tenant_theme(
    tenant_id: UUID,
    theme: TenantTheme,
    current_user: Annotated[CurrentUser, Depends(get_current_admin_user)],
    tenant_service: Annotated[TenantService, Depends(get_tenant_service)],
) -> TenantTheme:
    """Update tenant theme (admin only)."""
    updated = await tenant_service.update_theme(tenant_id, theme)
    return TenantTheme.model_validate(updated)


# Feature flags
@router.get("/{tenant_id}/features", response_model=List[FeatureFlag])
async def get_tenant_features(
    tenant_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_admin_user)],
    tenant_service: Annotated[TenantService, Depends(get_tenant_service)],
) -> List[FeatureFlag]:
    """Get tenant feature flags (admin only)."""
    features = await tenant_service.get_features(tenant_id)
    return [FeatureFlag(**f) for f in features]


@router.put("/{tenant_id}/features/{feature_key}")
async def toggle_feature(
    tenant_id: UUID,
    feature_key: str,
    enabled: bool,
    current_user: Annotated[CurrentUser, Depends(get_current_admin_user)],
    tenant_service: Annotated[TenantService, Depends(get_tenant_service)],
) -> FeatureFlag:
    """Toggle a feature flag (admin only)."""
    await tenant_service.set_feature(tenant_id, feature_key, enabled)
    return FeatureFlag(feature_key=feature_key, enabled=enabled)
