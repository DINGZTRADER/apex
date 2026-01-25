"""
Students/Portal API endpoints.
"""
from datetime import date
from decimal import Decimal
from typing import Annotated, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, EmailStr

from app.api.v1.deps import get_current_user, get_current_student, CurrentUser
from app.services.student import StudentService, get_student_service

router = APIRouter()


# ============ Student Schemas ============

class StudentBase(BaseModel):
    """Base student schema."""
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    enrollment_date: Optional[date] = None
    program: Optional[str] = None
    class_level: Optional[str] = None


class StudentCreate(StudentBase):
    """Create student."""
    parent_email: Optional[EmailStr] = None
    parent_name: Optional[str] = None
    parent_phone: Optional[str] = None


class StudentResponse(StudentBase):
    """Student response."""
    id: UUID
    student_id: str  # Human-readable ID like STU-2024-0001
    status: str  # active, inactive, graduated, withdrawn

    class Config:
        from_attributes = True


class StudentDetail(StudentResponse):
    """Detailed student view."""
    parent_name: Optional[str] = None
    parent_email: Optional[str] = None
    parent_phone: Optional[str] = None
    total_fees: Decimal
    total_paid: Decimal
    balance_due: Decimal


# ============ Portal Schemas ============

class PortalInvoice(BaseModel):
    """Invoice for student portal."""
    id: UUID
    invoice_number: str
    issued_date: date
    due_date: date
    description: str
    total: Decimal
    amount_paid: Decimal
    balance_due: Decimal
    status: str


class PortalPayment(BaseModel):
    """Payment history for portal."""
    id: UUID
    invoice_number: str
    amount: Decimal
    payment_date: date
    payment_method: str
    reference: Optional[str]


class AcademicStatus(BaseModel):
    """Academic status for portal."""
    program: str
    class_level: str
    enrollment_date: date
    status: str
    gpa: Optional[float] = None
    attendance_rate: Optional[float] = None
    current_courses: List[str] = []


# ============ Admin Student Endpoints ============

@router.get("", response_model=List[StudentResponse])
async def list_students(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    student_service: Annotated[StudentService, Depends(get_student_service)],
    status_filter: Optional[str] = Query(None),
    program: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0),
) -> List[StudentResponse]:
    """List students with filters (admin)."""
    return await student_service.get_students(
        tenant_id=current_user.tenant_id,
        status_filter=status_filter,
        program=program,
        search=search,
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
async def create_student(
    student: StudentCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    student_service: Annotated[StudentService, Depends(get_student_service)],
) -> StudentResponse:
    """Create a new student (admin)."""
    return await student_service.create_student(
        tenant_id=current_user.tenant_id,
        data=student,
    )


@router.get("/{student_id}", response_model=StudentDetail)
async def get_student(
    student_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    student_service: Annotated[StudentService, Depends(get_student_service)],
) -> StudentDetail:
    """Get student details (admin)."""
    student = await student_service.get_student(
        tenant_id=current_user.tenant_id,
        student_id=student_id,
    )
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )
    return student


@router.patch("/{student_id}", response_model=StudentResponse)
async def update_student(
    student_id: UUID,
    updates: StudentBase,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    student_service: Annotated[StudentService, Depends(get_student_service)],
) -> StudentResponse:
    """Update student (admin)."""
    student = await student_service.update_student(
        tenant_id=current_user.tenant_id,
        student_id=student_id,
        data=updates,
    )
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )
    return student


# ============ Portal Endpoints (Student/Parent Access) ============

@router.get("/portal/profile", response_model=StudentDetail)
async def get_portal_profile(
    current_user: Annotated[CurrentUser, Depends(get_current_student)],
    student_service: Annotated[StudentService, Depends(get_student_service)],
) -> StudentDetail:
    """Get student's own profile (portal)."""
    return await student_service.get_student(
        tenant_id=current_user.tenant_id,
        student_id=current_user.student_id,
    )


@router.get("/portal/invoices", response_model=List[PortalInvoice])
async def get_portal_invoices(
    current_user: Annotated[CurrentUser, Depends(get_current_student)],
    student_service: Annotated[StudentService, Depends(get_student_service)],
    status_filter: Optional[str] = Query(None),
) -> List[PortalInvoice]:
    """Get student's invoices (portal)."""
    return await student_service.get_student_invoices(
        tenant_id=current_user.tenant_id,
        student_id=current_user.student_id,
        status_filter=status_filter,
    )


@router.get("/portal/payments", response_model=List[PortalPayment])
async def get_portal_payments(
    current_user: Annotated[CurrentUser, Depends(get_current_student)],
    student_service: Annotated[StudentService, Depends(get_student_service)],
) -> List[PortalPayment]:
    """Get student's payment history (portal)."""
    return await student_service.get_student_payments(
        tenant_id=current_user.tenant_id,
        student_id=current_user.student_id,
    )


@router.get("/portal/balance")
async def get_portal_balance(
    current_user: Annotated[CurrentUser, Depends(get_current_student)],
    student_service: Annotated[StudentService, Depends(get_student_service)],
) -> dict:
    """Get student's outstanding balance (portal)."""
    balance = await student_service.get_student_balance(
        tenant_id=current_user.tenant_id,
        student_id=current_user.student_id,
    )
    return {
        "total_fees": balance.total_fees,
        "total_paid": balance.total_paid,
        "balance_due": balance.balance_due,
    }


@router.get("/portal/academic", response_model=AcademicStatus)
async def get_portal_academic(
    current_user: Annotated[CurrentUser, Depends(get_current_student)],
    student_service: Annotated[StudentService, Depends(get_student_service)],
) -> AcademicStatus:
    """Get student's academic status (portal)."""
    return await student_service.get_academic_status(
        tenant_id=current_user.tenant_id,
        student_id=current_user.student_id,
    )
