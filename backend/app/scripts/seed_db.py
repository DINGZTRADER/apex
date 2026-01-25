import asyncio
import os
import sys
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.database import Base, get_async_database_url
from app.core.security import hash_password
from app.models.tenant import Tenant, TenantTheme, TenantFeature, Role, RolePermission
from app.models.user import User


async def seed_database():
    """Seed the database with initial data."""
    
    # Get passwords from environment variables
    admin_password = os.getenv("DEFAULT_ADMIN_PASSWORD", "admin123")
    finance_password = os.getenv("DEFAULT_FINANCE_PASSWORD", "finance123")
    student_password = os.getenv("DEFAULT_STUDENT_PASSWORD", "student123")
    tenant_currency = os.getenv("DEFAULT_TENANT_CURRENCY", "UGX")

    engine = create_async_engine(get_async_database_url(settings.database_url), echo=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with engine.begin() as conn:
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
    
    async with async_session() as db:
        try:
            # 1. Create default tenant
            print("Creating default tenant...")
            tenant = Tenant(
                name="Demo Institution",
                code="default",
                status="active",
                currency=tenant_currency,
            )
            db.add(tenant)
            await db.flush()
            
            # 2. Create tenant theme
            print("Creating tenant theme...")
            theme = TenantTheme(
                tenant_id=tenant.id,
                primary_color="#3B82F6",
                secondary_color="#1E40AF",
                font_family="Inter, sans-serif",
            )
            db.add(theme)
            
            # 3. Create feature flags
            print("Creating feature flags...")
            features = [
                TenantFeature(tenant_id=tenant.id, feature_key="owner_dashboard", enabled=True),
                TenantFeature(tenant_id=tenant.id, feature_key="finance_module", enabled=True),
                TenantFeature(tenant_id=tenant.id, feature_key="student_portal", enabled=True),
                TenantFeature(tenant_id=tenant.id, feature_key="parent_portal", enabled=True),
                TenantFeature(tenant_id=tenant.id, feature_key="paystack_gateway", enabled=True),
                TenantFeature(tenant_id=tenant.id, feature_key="flutterwave_gateway", enabled=True),
                TenantFeature(tenant_id=tenant.id, feature_key="expense_management", enabled=True),
            ]
            db.add_all(features)
            
            # 4. Create roles
            print("Creating roles...")
            roles_data = [
                ("owner", "Institution Owner - Full access"),
                ("admin", "Administrator - System configuration"),
                ("finance", "Finance Staff - Billing and payments"),
                ("teacher", "Teacher - Academic management"),
                ("student", "Student - Portal access"),
                ("parent", "Parent - Portal access"),
            ]
            
            roles = {}
            for role_name, description in roles_data:
                role = Role(
                    tenant_id=tenant.id,
                    name=role_name,
                    description=description,
                    is_system=role_name in ["owner", "admin", "student", "parent"],
                )
                db.add(role)
                await db.flush()
                roles[role_name] = role
            
            # 5. Create role permissions
            print("Creating role permissions...")
            owner_permissions = [
                ("dashboard", "*"),
                ("finance", "*"),
                ("students", "*"),
                ("settings", "*"),
                ("reports", "*"),
            ]
            for resource, action in owner_permissions:
                db.add(RolePermission(
                    role_id=roles["owner"].id,
                    resource=resource,
                    action=action,
                ))
            
            finance_permissions = [
                ("finance", "*"),
                ("students", "read"),
                ("reports", "read"),
            ]
            for resource, action in finance_permissions:
                db.add(RolePermission(
                    role_id=roles["finance"].id,
                    resource=resource,
                    action=action,
                ))
            
            # 6. Create admin user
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
            
            # 7. Create finance user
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
            
            # 8. Create test student user
            print("Creating test student...")
            student_user = User(
                tenant_id=tenant.id,
                email="student@demo.edu",
                hashed_password=hash_password(student_password),
                name="John Doe",
                role="student",
                is_active=True,
            )
            db.add(student_user)
            
            await db.commit()
            
            print("\n" + "="*50)
            print("✅ Database seeded successfully!")
            print("="*50)
            print("\nCredentials have been set based on your .env file.")
            print(f"Login with the emails provided (e.g., admin@demo.edu) and the passwords")
            print("you have set in DEFAULT_ADMIN_PASSWORD, etc.")
            print(f"\n🏫 Tenant Code: default")
            print("="*50 + "\n")
            
        except Exception as e:
            await db.rollback()
            print(f"❌ Error seeding database: {e}")
            raise
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(seed_database())

