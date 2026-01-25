"""
Application configuration using Pydantic Settings.

Loads configuration from environment variables with sensible defaults.
"""
from typing import List, Optional
from pydantic_settings import BaseSettings
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "APEX Education Management System"
    debug: bool = True
    
    # Security
    secret_key: str = "dev-secret-key-change-in-production-min-32-chars"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # Database - SQLite by default for local dev, PostgreSQL for production
    database_url: str = "sqlite+aiosqlite:///./apex_dev.db"
    
    # Redis (optional for local dev)
    redis_url: Optional[str] = None
    
    # Odoo connection
    odoo_url: str = "http://localhost:8069"
    odoo_db: str = "apex"
    
    # CORS
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8080"]
    
    # Default tenant
    default_tenant_code: str = "default"
    
    # Payment gateways
    paystack_secret_key: Optional[str] = None
    paystack_public_key: Optional[str] = None
    flutterwave_secret_key: Optional[str] = None
    flutterwave_public_key: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
