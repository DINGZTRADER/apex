"""
Finance module API endpoints.
"""
from datetime import date
from decimal import Decimal
from typing import Annotated, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel

from app.api.v1.deps import get_current_user, CurrentUser
from app.services.finance import FinanceService, get_finance_service

router = APIRouter()


# ============ Fee Structures ============

class FeeStructureBase(BaseModel):
    """Base fee structure schema."""
    name: str
    description: Optional[str] = None
    amount: Decimal
    frequency: str  # one-time, monthly, quarterly, annually
    category: str


class FeeStructureCreate(FeeStructureBase):
    """Create fee structure."""
    pass


class FeeStructureResponse(FeeStructureBase):
    """Fee structure response."""
    id: UUID
    is_active: bool

    class Config:
        from_attributes = True


# ============ Invoices ============

class InvoiceLineItem(BaseModel):
    """Invoice line item."""
    description: str
    quantity: int = 1
    unit_price: Decimal
    total: Decimal


class InvoiceCreate(BaseModel):
    """Create invoice request."""
    student_id: UUID
    due_date: date
    line_items: List[InvoiceLineItem]
    notes: Optional[str] = None


class InvoiceResponse(BaseModel):
    """Invoice response."""
    id: UUID
    invoice_number: str
    student_id: UUID
    student_name: str
    issued_date: date
    due_date: date
    subtotal: Decimal
    tax: Decimal
    total: Decimal
    amount_paid: Decimal
    balance_due: Decimal
    status: str  # draft, sent, paid, partial, overdue, cancelled
    line_items: List[InvoiceLineItem]


# ============ Payments ============

class PaymentCreate(BaseModel):
    """Record payment."""
    invoice_id: UUID
    amount: Decimal
    payment_method: str
    reference: Optional[str] = None
    notes: Optional[str] = None


class PaymentResponse(BaseModel):
    """Payment response."""
    id: UUID
    invoice_id: UUID
    amount: Decimal
    payment_method: str
    payment_date: date
    reference: Optional[str]
    status: str


# ============ Installments ============

class InstallmentPlanCreate(BaseModel):
    """Create installment plan."""
    invoice_id: UUID
    number_of_installments: int
    start_date: date
    frequency: str = "monthly"


class InstallmentResponse(BaseModel):
    """Installment schedule item."""
    installment_number: int
    due_date: date
    amount: Decimal
    status: str
    paid_date: Optional[date] = None


# ============ Expense Requests ============

class ExpenseRequestCreate(BaseModel):
    """Create expense request."""
    category: str
    amount: Decimal
    description: str
    receipt_url: Optional[str] = None


class ExpenseRequestResponse(BaseModel):
    """Expense request response."""
    id: UUID
    submitted_by: str
    category: str
    amount: Decimal
    description: str
    status: str  # pending, approved, rejected
    submitted_at: date
    approved_by: Optional[str] = None
    approved_at: Optional[date] = None


# ============ Fee Structure Endpoints ============

@router.get("/fee-structures", response_model=List[FeeStructureResponse])
async def list_fee_structures(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
    active_only: bool = Query(True),
) -> List[FeeStructureResponse]:
    """List all fee structures."""
    return await finance_service.get_fee_structures(
        tenant_id=current_user.tenant_id,
        active_only=active_only,
    )


@router.post("/fee-structures", response_model=FeeStructureResponse, status_code=status.HTTP_201_CREATED)
async def create_fee_structure(
    fee_structure: FeeStructureCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
) -> FeeStructureResponse:
    """Create a new fee structure."""
    return await finance_service.create_fee_structure(
        tenant_id=current_user.tenant_id,
        data=fee_structure,
    )


# ============ Invoice Endpoints ============

@router.get("/invoices", response_model=List[InvoiceResponse])
async def list_invoices(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
    status_filter: Optional[str] = Query(None),
    student_id: Optional[UUID] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0),
) -> List[InvoiceResponse]:
    """List invoices with optional filters."""
    return await finance_service.get_invoices(
        tenant_id=current_user.tenant_id,
        status_filter=status_filter,
        student_id=student_id,
        limit=limit,
        offset=offset,
    )


@router.post("/invoices", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
async def create_invoice(
    invoice: InvoiceCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
) -> InvoiceResponse:
    """Create a new invoice."""
    return await finance_service.create_invoice(
        tenant_id=current_user.tenant_id,
        data=invoice,
    )


@router.get("/invoices/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(
    invoice_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
) -> InvoiceResponse:
    """Get invoice by ID."""
    invoice = await finance_service.get_invoice(
        tenant_id=current_user.tenant_id,
        invoice_id=invoice_id,
    )
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )
    return invoice


@router.post("/invoices/{invoice_id}/send")
async def send_invoice(
    invoice_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
) -> dict:
    """Send invoice to student/parent."""
    await finance_service.send_invoice(
        tenant_id=current_user.tenant_id,
        invoice_id=invoice_id,
    )
    return {"message": "Invoice sent successfully"}


# ============ Payment Endpoints ============

@router.post("/payments", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def record_payment(
    payment: PaymentCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
) -> PaymentResponse:
    """Record a payment against an invoice."""
    return await finance_service.record_payment(
        tenant_id=current_user.tenant_id,
        data=payment,
    )


@router.get("/invoices/{invoice_id}/payments", response_model=List[PaymentResponse])
async def get_invoice_payments(
    invoice_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
) -> List[PaymentResponse]:
    """Get all payments for an invoice."""
    return await finance_service.get_invoice_payments(
        tenant_id=current_user.tenant_id,
        invoice_id=invoice_id,
    )


# ============ Installment Endpoints ============

@router.post("/invoices/{invoice_id}/installments", response_model=List[InstallmentResponse])
async def create_installment_plan(
    invoice_id: UUID,
    plan: InstallmentPlanCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
) -> List[InstallmentResponse]:
    """Create an installment plan for an invoice."""
    return await finance_service.create_installment_plan(
        tenant_id=current_user.tenant_id,
        data=plan,
    )


@router.get("/invoices/{invoice_id}/installments", response_model=List[InstallmentResponse])
async def get_installments(
    invoice_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
) -> List[InstallmentResponse]:
    """Get installment schedule for an invoice."""
    return await finance_service.get_installments(
        tenant_id=current_user.tenant_id,
        invoice_id=invoice_id,
    )


# ============ Expense Endpoints ============

@router.get("/expenses", response_model=List[ExpenseRequestResponse])
async def list_expenses(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
    status_filter: Optional[str] = Query(None),
) -> List[ExpenseRequestResponse]:
    """List expense requests."""
    return await finance_service.get_expenses(
        tenant_id=current_user.tenant_id,
        status_filter=status_filter,
    )


@router.post("/expenses", response_model=ExpenseRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_expense(
    expense: ExpenseRequestCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
) -> ExpenseRequestResponse:
    """Submit an expense request."""
    return await finance_service.create_expense(
        tenant_id=current_user.tenant_id,
        user_id=current_user.id,
        data=expense,
    )


@router.post("/expenses/{expense_id}/approve")
async def approve_expense(
    expense_id: UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
) -> dict:
    """Approve an expense request."""
    await finance_service.approve_expense(
        tenant_id=current_user.tenant_id,
        expense_id=expense_id,
        approver_id=current_user.id,
    )
    return {"message": "Expense approved"}


@router.post("/expenses/{expense_id}/reject")
async def reject_expense(
    expense_id: UUID,
    reason: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    finance_service: Annotated[FinanceService, Depends(get_finance_service)],
) -> dict:
    """Reject an expense request."""
    await finance_service.reject_expense(
        tenant_id=current_user.tenant_id,
        expense_id=expense_id,
        reason=reason,
    )
    return {"message": "Expense rejected"}
