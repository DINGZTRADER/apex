"""
Finance service for fee management, invoices, payments.
"""
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any, List, Optional
from uuid import UUID

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import Invoice, Payment
from app.models.university import Student


class FinanceService:
    """Service for finance operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # Fee Structures (placeholder - needs model)
    async def get_fee_structures(
        self,
        tenant_id: UUID,
        active_only: bool = True,
    ) -> List[Any]:
        """Get fee structures for tenant."""
        # Placeholder - implement with FeeStructure model
        return []

    async def create_fee_structure(
        self,
        tenant_id: UUID,
        data: Any,
    ) -> Any:
        """Create fee structure."""
        # Placeholder
        return {}

    # Invoices
    async def get_invoices(
        self,
        tenant_id: UUID,
        status_filter: Optional[str] = None,
        student_id: Optional[UUID] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Any]:
        """Get invoices with filters."""
        conditions = [Invoice.tenant_id == tenant_id]
        
        if status_filter:
            conditions.append(Invoice.status == status_filter)
        if student_id:
            conditions.append(Invoice.student_id == student_id)

        result = await self.db.execute(
            select(Invoice)
            .where(and_(*conditions))
            .order_by(Invoice.issued_date.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def get_invoice(
        self,
        tenant_id: UUID,
        invoice_id: UUID,
    ) -> Optional[Invoice]:
        """Get single invoice."""
        result = await self.db.execute(
            select(Invoice).where(
                and_(
                    Invoice.id == invoice_id,
                    Invoice.tenant_id == tenant_id,
                )
            )
        )
        return result.scalar_one_or_none()

    async def create_invoice(
        self,
        tenant_id: UUID,
        data: Any,
    ) -> Invoice:
        """Create new invoice."""
        # Generate invoice number
        count_result = await self.db.execute(
            select(Invoice).where(Invoice.tenant_id == tenant_id)
        )
        count = len(list(count_result.scalars().all()))
        invoice_number = f"INV-{datetime.now().year}-{count + 1:05d}"

        # Calculate totals from line items
        subtotal = sum(
            item.quantity * item.unit_price for item in data.line_items
        )
        tax = 0  # Configure tax from tenant settings
        total = subtotal + tax

        invoice = Invoice(
            tenant_id=tenant_id,
            student_id=data.student_id,
            invoice_number=invoice_number,
            due_date=data.due_date,
            subtotal=float(subtotal),
            tax=float(tax),
            total=float(total),
            balance_due=float(total),
            status="draft",
            notes=data.notes,
        )
        self.db.add(invoice)
        await self.db.commit()
        await self.db.refresh(invoice)
        return invoice

    async def send_invoice(
        self,
        tenant_id: UUID,
        invoice_id: UUID,
    ) -> None:
        """Mark invoice as sent."""
        invoice = await self.get_invoice(tenant_id, invoice_id)
        if invoice:
            invoice.status = "sent"
            await self.db.commit()
            # TODO: Send email notification

    # Payments
    async def record_payment(
        self,
        tenant_id: UUID,
        data: Any,
    ) -> Payment:
        """Record a payment against an invoice."""
        invoice = await self.get_invoice(tenant_id, data.invoice_id)
        if not invoice:
            raise ValueError("Invoice not found")

        payment = Payment(
            tenant_id=tenant_id,
            invoice_id=data.invoice_id,
            amount=float(data.amount),
            payment_method=data.payment_method,
            reference=data.reference,
            notes=data.notes,
            status="completed",
        )
        self.db.add(payment)

        # Update invoice
        invoice.amount_paid += float(data.amount)
        invoice.balance_due = invoice.total - invoice.amount_paid

        if invoice.balance_due <= 0:
            invoice.status = "paid"
        else:
            invoice.status = "partial"

        await self.db.commit()
        await self.db.refresh(payment)
        return payment

    async def get_invoice_payments(
        self,
        tenant_id: UUID,
        invoice_id: UUID,
    ) -> List[Payment]:
        """Get all payments for an invoice."""
        result = await self.db.execute(
            select(Payment).where(
                and_(
                    Payment.invoice_id == invoice_id,
                    Payment.tenant_id == tenant_id,
                )
            ).order_by(Payment.payment_date.desc())
        )
        return list(result.scalars().all())

    # Installments
    async def create_installment_plan(
        self,
        tenant_id: UUID,
        data: Any,
    ) -> List[dict]:
        """Create installment plan for an invoice."""
        invoice = await self.get_invoice(tenant_id, data.invoice_id)
        if not invoice:
            raise ValueError("Invoice not found")

        # Calculate installment amounts
        total = invoice.balance_due
        num_installments = data.number_of_installments
        base_amount = total / num_installments

        installments = []
        current_date = data.start_date

        for i in range(num_installments):
            # Last installment gets remainder to handle rounding
            if i == num_installments - 1:
                amount = total - (base_amount * (num_installments - 1))
            else:
                amount = base_amount

            installments.append({
                "installment_number": i + 1,
                "due_date": current_date,
                "amount": round(amount, 2),
                "status": "pending",
            })

            # Next due date based on frequency
            if data.frequency == "monthly":
                current_date = current_date + timedelta(days=30)
            elif data.frequency == "weekly":
                current_date = current_date + timedelta(days=7)
            elif data.frequency == "quarterly":
                current_date = current_date + timedelta(days=90)

        # Store installment plan in invoice or separate table
        return installments

    async def get_installments(
        self,
        tenant_id: UUID,
        invoice_id: UUID,
    ) -> List[dict]:
        """Get installment schedule for an invoice."""
        # Placeholder - needs installment model
        return []

    # Expenses
    async def get_expenses(
        self,
        tenant_id: UUID,
        status_filter: Optional[str] = None,
    ) -> List[Any]:
        """Get expense requests."""
        # Placeholder - needs expense model
        return []

    async def create_expense(
        self,
        tenant_id: UUID,
        user_id: UUID,
        data: Any,
    ) -> Any:
        """Create expense request."""
        # Placeholder
        return {}

    async def approve_expense(
        self,
        tenant_id: UUID,
        expense_id: UUID,
        approver_id: UUID,
    ) -> None:
        """Approve expense request."""
        # Placeholder
        pass

    async def reject_expense(
        self,
        tenant_id: UUID,
        expense_id: UUID,
        reason: str,
    ) -> None:
        """Reject expense request."""
        # Placeholder
        pass


async def get_finance_service() -> FinanceService:
    """Dependency to get finance service."""
    from app.core.database import async_session
    async with async_session() as session:
        yield FinanceService(session)
