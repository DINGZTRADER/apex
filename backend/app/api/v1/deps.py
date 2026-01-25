"""
API Dependencies - Authentication and authorization helpers.
"""
from typing import Annotated, Optional
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel

from app.core.security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


class CurrentUser(BaseModel):
    """Current authenticated user context."""
    id: UUID
    email: str
    name: str
    role: str
    tenant_id: UUID
    student_id: Optional[UUID] = None  # If user is a student


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
) -> CurrentUser:
    """
    Get current authenticated user from JWT token.
    
    Raises HTTP 401 if token is invalid or expired.
    """
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return CurrentUser(
        id=UUID(payload["sub"]),
        email=payload.get("email", ""),
        name=payload.get("name", ""),
        role=payload["role"],
        tenant_id=UUID(payload["tenant_id"]),
        student_id=UUID(payload["student_id"]) if payload.get("student_id") else None,
    )


async def get_current_admin_user(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUser:
    """
    Get current user and verify admin role.
    
    Raises HTTP 403 if user is not an admin.
    """
    if current_user.role not in ("admin", "superadmin", "owner"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


async def get_current_finance_user(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUser:
    """
    Get current user and verify finance access.
    
    Raises HTTP 403 if user doesn't have finance access.
    """
    allowed_roles = ("admin", "superadmin", "owner", "finance", "accountant")
    if current_user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Finance access required",
        )
    return current_user


async def get_current_student(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUser:
    """
    Get current user and verify student/parent role.
    
    For portal access - students and parents can access.
    """
    allowed_roles = ("student", "parent", "admin", "superadmin")
    if current_user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Portal access required",
        )
    return current_user


class PermissionChecker:
    """
    Role-based permission checker.
    
    Usage:
        @router.get("/sensitive")
        async def sensitive_endpoint(
            current_user: Annotated[
                CurrentUser,
                Depends(PermissionChecker(["admin", "finance"]))
            ]
        ):
            ...
    """
    
    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles
    
    async def __call__(
        self,
        current_user: Annotated[CurrentUser, Depends(get_current_user)],
    ) -> CurrentUser:
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required roles: {', '.join(self.allowed_roles)}",
            )
        return current_user
