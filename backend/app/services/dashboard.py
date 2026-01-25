"""
Dashboard service for owner/executive dashboard.
"""
from datetime import date, datetime, timedelta
from typing import Any, List, Optional
from uuid import UUID

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import Invoice, Payment


class DashboardService:
    """Service for dashboard metrics and analytics."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_overview(
        self,
        tenant_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> Any:
        """Get complete dashboard overview."""
        revenue = await self.get_revenue_stats(tenant_id)
        outstanding = await self.get_outstanding_fees(tenant_id)
        ar_aging = await self.get_ar_aging(tenant_id)
        expenses = await self.get_expenses_summary(tenant_id)
        cash_vs_billed = await self.get_cash_vs_billed(tenant_id)
        
        return {
            "revenue": revenue,
            "outstanding": outstanding,
            "ar_aging": ar_aging,
            "expenses": expenses,
            "cash_vs_billed": cash_vs_billed,
        }

    async def get_revenue_stats(
        self,
        tenant_id: UUID,
        year: Optional[int] = None,
    ) -> dict:
        """Get revenue statistics for the year."""
        current_year = year or datetime.now().year
        year_start = datetime(current_year, 1, 1)
        month_start = datetime(datetime.now().year, datetime.now().month, 1)
        prev_year_start = datetime(current_year - 1, 1, 1)
        prev_year_end = datetime(current_year - 1, 12, 31)

        # YTD Revenue
        ytd_result = await self.db.execute(
            select(func.sum(Payment.amount)).where(
                and_(
                    Payment.tenant_id == tenant_id,
                    Payment.payment_date >= year_start,
                    Payment.status == "completed",
                )
            )
        )
        ytd_revenue = ytd_result.scalar() or 0.0

        # MTD Revenue
        mtd_result = await self.db.execute(
            select(func.sum(Payment.amount)).where(
                and_(
                    Payment.tenant_id == tenant_id,
                    Payment.payment_date >= month_start,
                    Payment.status == "completed",
                )
            )
        )
        mtd_revenue = mtd_result.scalar() or 0.0

        # Previous Year Revenue
        prev_result = await self.db.execute(
            select(func.sum(Payment.amount)).where(
                and_(
                    Payment.tenant_id == tenant_id,
                    Payment.payment_date >= prev_year_start,
                    Payment.payment_date <= prev_year_end,
                    Payment.status == "completed",
                )
            )
        )
        prev_year_revenue = prev_result.scalar() or 0.0

        # Growth percentage
        growth = 0.0
        if prev_year_revenue > 0:
            growth = ((ytd_revenue - prev_year_revenue) / prev_year_revenue) * 100

        return {
            "ytd_revenue": float(ytd_revenue),
            "mtd_revenue": float(mtd_revenue),
            "previous_year_revenue": float(prev_year_revenue),
            "growth_percentage": round(growth, 2),
        }

    async def get_outstanding_fees(self, tenant_id: UUID) -> dict:
        """Get outstanding fees breakdown."""
        today = datetime.now()
        thirty_days_ago = today - timedelta(days=30)
        sixty_days_ago = today - timedelta(days=60)
        ninety_days_ago = today - timedelta(days=90)

        # Total outstanding
        total_result = await self.db.execute(
            select(func.sum(Invoice.balance_due)).where(
                and_(
                    Invoice.tenant_id == tenant_id,
                    Invoice.balance_due > 0,
                    Invoice.status.in_(["sent", "partial", "overdue"]),
                )
            )
        )
        total = total_result.scalar() or 0.0

        # 30 days overdue
        overdue_30 = await self._get_overdue_amount(
            tenant_id, thirty_days_ago, today
        )
        
        # 60 days overdue
        overdue_60 = await self._get_overdue_amount(
            tenant_id, sixty_days_ago, thirty_days_ago
        )
        
        # 90+ days overdue
        overdue_90 = await self._get_overdue_amount(
            tenant_id, None, ninety_days_ago
        )

        return {
            "total_outstanding": float(total),
            "overdue_30_days": float(overdue_30),
            "overdue_60_days": float(overdue_60),
            "overdue_90_plus_days": float(overdue_90),
        }

    async def _get_overdue_amount(
        self,
        tenant_id: UUID,
        start_date: Optional[datetime],
        end_date: datetime,
    ) -> float:
        """Get overdue amount for a date range."""
        conditions = [
            Invoice.tenant_id == tenant_id,
            Invoice.balance_due > 0,
            Invoice.due_date <= end_date,
        ]
        if start_date:
            conditions.append(Invoice.due_date > start_date)

        result = await self.db.execute(
            select(func.sum(Invoice.balance_due)).where(and_(*conditions))
        )
        return result.scalar() or 0.0

    async def get_ar_aging(self, tenant_id: UUID) -> List[dict]:
        """Get accounts receivable aging buckets."""
        today = datetime.now()
        buckets = [
            ("Current", today, None),
            ("1-30 Days", today - timedelta(days=30), today),
            ("31-60 Days", today - timedelta(days=60), today - timedelta(days=30)),
            ("61-90 Days", today - timedelta(days=90), today - timedelta(days=60)),
            ("90+ Days", None, today - timedelta(days=90)),
        ]

        result = []
        for bucket_name, start, end in buckets:
            conditions = [
                Invoice.tenant_id == tenant_id,
                Invoice.balance_due > 0,
            ]
            if end:
                conditions.append(Invoice.due_date <= end)
            if start:
                conditions.append(Invoice.due_date > start)

            query = await self.db.execute(
                select(
                    func.sum(Invoice.balance_due),
                    func.count(Invoice.id),
                ).where(and_(*conditions))
            )
            row = query.first()
            amount = row[0] or 0.0
            count = row[1] or 0

            result.append({
                "bucket": bucket_name,
                "amount": float(amount),
                "count": count,
            })

        return result

    async def get_expenses_summary(
        self,
        tenant_id: UUID,
        year: Optional[int] = None,
        month: Optional[int] = None,
    ) -> dict:
        """Get expense summary (placeholder - needs expense model)."""
        # Placeholder implementation
        return {
            "total_expenses": 0.0,
            "approved_expenses": 0.0,
            "pending_approval": 0.0,
            "by_category": {},
        }

    async def get_cash_vs_billed(
        self,
        tenant_id: UUID,
        periods: int = 12,
    ) -> List[dict]:
        """Get cash vs billed comparison for last N periods."""
        result = []
        today = datetime.now()

        for i in range(periods - 1, -1, -1):
            # Calculate month start/end
            month_date = today - timedelta(days=i * 30)
            month_start = datetime(month_date.year, month_date.month, 1)
            if month_date.month == 12:
                month_end = datetime(month_date.year + 1, 1, 1)
            else:
                month_end = datetime(month_date.year, month_date.month + 1, 1)

            # Billed amount
            billed_result = await self.db.execute(
                select(func.sum(Invoice.total)).where(
                    and_(
                        Invoice.tenant_id == tenant_id,
                        Invoice.issued_date >= month_start,
                        Invoice.issued_date < month_end,
                    )
                )
            )
            billed = billed_result.scalar() or 0.0

            # Cash collected
            cash_result = await self.db.execute(
                select(func.sum(Payment.amount)).where(
                    and_(
                        Payment.tenant_id == tenant_id,
                        Payment.payment_date >= month_start,
                        Payment.payment_date < month_end,
                        Payment.status == "completed",
                    )
                )
            )
            cash = cash_result.scalar() or 0.0

            # Collection rate
            rate = (cash / billed * 100) if billed > 0 else 0.0

            result.append({
                "period": month_start.strftime("%Y-%m"),
                "billed_amount": float(billed),
                "cash_collected": float(cash),
                "collection_rate": round(rate, 2),
            })

        return result


async def get_dashboard_service() -> DashboardService:
    """Dependency to get dashboard service."""
    from app.core.database import async_session
    async with async_session() as session:
        yield DashboardService(session)
