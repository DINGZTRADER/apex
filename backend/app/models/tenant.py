"""
SQLAlchemy Models for Multi-Tenant Customization Engine.

These models implement the core customization data model from the APEX spec:
- Tenant: Institution/organization
- TenantSettings: Key-value configuration store
- TenantTheme: Branding (colors, logos, fonts)
- TenantFeatures: Feature flags for monetization
- Role/RolePermission: RBAC
- Workflow: Data-driven state machines
"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Tenant(Base):
    """
    Institution/organization tenant.
    
    Each institution is a tenant with isolated data and configuration.
    """
    __tablename__ = "tenants"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), default="active")
    timezone: Mapped[str] = mapped_column(String(50), default="UTC")
    currency: Mapped[str] = mapped_column(String(3), default="UGX")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    # Relationships
    settings: Mapped[list["TenantSetting"]] = relationship(
        back_populates="tenant",
        cascade="all, delete-orphan",
    )
    theme: Mapped[Optional["TenantTheme"]] = relationship(
        back_populates="tenant",
        uselist=False,
        cascade="all, delete-orphan",
    )
    features: Mapped[list["TenantFeature"]] = relationship(
        back_populates="tenant",
        cascade="all, delete-orphan",
    )
    workflows: Mapped[list["Workflow"]] = relationship(
        back_populates="tenant",
        cascade="all, delete-orphan",
    )


class TenantSetting(Base):
    """
    Key-value configuration store for tenant customization.
    
    All variability lives here: finance rules, academic terms,
    approval thresholds, installment policies, etc.
    """
    __tablename__ = "tenant_settings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    key: Mapped[str] = mapped_column(String(100), nullable=False)
    value_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    value_type: Mapped[str] = mapped_column(String(20), default="json")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    __table_args__ = (
        UniqueConstraint("tenant_id", "key", name="uq_tenant_setting"),
    )

    # Relationships
    tenant: Mapped["Tenant"] = relationship(back_populates="settings")


class TenantTheme(Base):
    """
    Tenant branding and theme configuration.
    
    Frontend uses CSS variables only - no CSS forks.
    """
    __tablename__ = "tenant_themes"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        primary_key=True,
    )
    logo_url: Mapped[Optional[str]] = mapped_column(String(500))
    primary_color: Mapped[str] = mapped_column(String(20), default="#3B82F6")
    secondary_color: Mapped[str] = mapped_column(String(20), default="#1E40AF")
    font_family: Mapped[str] = mapped_column(String(100), default="Inter, sans-serif")
    login_background_url: Mapped[Optional[str]] = mapped_column(String(500))
    custom_css: Mapped[Optional[str]] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    # Relationships
    tenant: Mapped["Tenant"] = relationship(back_populates="theme")


class TenantFeature(Base):
    """
    Feature flags for monetization control.
    
    Used to enable: Dashboards, Portals, Payment gateways, Advanced workflows.
    """
    __tablename__ = "tenant_features"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    feature_key: Mapped[str] = mapped_column(String(100), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)

    __table_args__ = (
        UniqueConstraint("tenant_id", "feature_key", name="uq_tenant_feature"),
    )

    # Relationships
    tenant: Mapped["Tenant"] = relationship(back_populates="features")


class Role(Base):
    """
    Role definition for RBAC.
    
    Enforced in API Gateway and frontend route guards.
    """
    __tablename__ = "roles"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255))
    is_system: Mapped[bool] = mapped_column(Boolean, default=False)

    __table_args__ = (
        UniqueConstraint("tenant_id", "name", name="uq_tenant_role"),
    )

    # Relationships
    permissions: Mapped[list["RolePermission"]] = relationship(
        back_populates="role",
        cascade="all, delete-orphan",
    )


class RolePermission(Base):
    """
    Permission mapping for roles.
    
    Resource + Action granularity (e.g., invoices.read, invoices.create).
    """
    __tablename__ = "role_permissions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    role_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    resource: Mapped[str] = mapped_column(String(50), nullable=False)
    action: Mapped[str] = mapped_column(String(20), nullable=False)
    allowed: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (
        UniqueConstraint("role_id", "resource", "action", name="uq_role_permission"),
    )

    # Relationships
    role: Mapped["Role"] = relationship(back_populates="permissions")


class Workflow(Base):
    """
    Data-driven workflow/state machine definition.
    
    No hard-coded workflows - all driven by configuration.
    """
    __tablename__ = "workflows"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255))
    states_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    transitions_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
    )

    __table_args__ = (
        UniqueConstraint("tenant_id", "entity_type", "name", name="uq_tenant_workflow"),
    )

    # Relationships
    tenant: Mapped["Tenant"] = relationship(back_populates="workflows")
