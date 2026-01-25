"""
Owner/Executive Dashboard API endpoints.
"""
from datetime import date
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.api.v1.deps import get_current_user, CurrentUser
from app.services.dashboard import DashboardService, get_dashboard_service

router = APIRouter()


class RevenueStats(BaseModel):
    """Revenue statistics."""
    ytd_revenue: float
    mtd_revenue: float
    previous_year_revenue: float
    growth_percentage: float


class OutstandingFees(BaseModel):
    """Outstanding fees breakdown."""
    total_outstanding: float
    overdue_30_days: float
    overdue_60_days: float
    overdue_90_plus_days: float


class ARAgingBucket(BaseModel):
    """Accounts receivable aging bucket."""
    bucket: str
    amount: float
    count: int


class ExpenseSummary(BaseModel):
    """Expense summary."""
    total_expenses: float
    approved_expenses: float
    pending_approval: float
    by_category: dict


class CashVsBilled(BaseModel):
    """Cash collected vs billed comparison."""
    period: str
    billed_amount: float
    cash_collected: float
    collection_rate: float


class DashboardOverview(BaseModel):
    """Complete dashboard overview."""
    revenue: RevenueStats
    outstanding: OutstandingFees
    ar_aging: List[ARAgingBucket]
    expenses: ExpenseSummary
    cash_vs_billed: List[CashVsBilled]


@router.get("/overview", response_model=DashboardOverview)
async def get_dashboard_overview(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    dashboard_service: Annotated[DashboardService, Depends(get_dashboard_service)],
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
) -> DashboardOverview:
    """
    Get complete dashboard overview.
    
    Returns YTD revenue, outstanding fees, AR aging, expenses,
    and cash vs billed comparison.
    """
    return await dashboard_service.get_overview(
        tenant_id=current_user.tenant_id,
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/revenue", response_model=RevenueStats)
async def get_revenue_stats(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    dashboard_service: Annotated[DashboardService, Depends(get_dashboard_service)],
    year: Optional[int] = Query(None),
) -> RevenueStats:
    """Get revenue statistics for the year."""
    return await dashboard_service.get_revenue_stats(
        tenant_id=current_user.tenant_id,
        year=year,
    )


@router.get("/outstanding", response_model=OutstandingFees)
async def get_outstanding_fees(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    dashboard_service: Annotated[DashboardService, Depends(get_dashboard_service)],
) -> OutstandingFees:
    """Get outstanding fees breakdown."""
    return await dashboard_service.get_outstanding_fees(
        tenant_id=current_user.tenant_id,
    )


@router.get("/ar-aging", response_model=List[ARAgingBucket])
async def get_ar_aging(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    dashboard_service: Annotated[DashboardService, Depends(get_dashboard_service)],
) -> List[ARAgingBucket]:
    """Get accounts receivable aging report."""
    return await dashboard_service.get_ar_aging(
        tenant_id=current_user.tenant_id,
    )


@router.get("/expenses", response_model=ExpenseSummary)
async def get_expenses_summary(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    dashboard_service: Annotated[DashboardService, Depends(get_dashboard_service)],
    year: Optional[int] = Query(None),
    month: Optional[int] = Query(None),
) -> ExpenseSummary:
    """Get expense summary with category breakdown."""
    return await dashboard_service.get_expenses_summary(
        tenant_id=current_user.tenant_id,
        year=year,
        month=month,
    )


@router.get("/cash-vs-billed", response_model=List[CashVsBilled])
async def get_cash_vs_billed(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    dashboard_service: Annotated[DashboardService, Depends(get_dashboard_service)],
    periods: int = Query(12, ge=1, le=24),
) -> List[CashVsBilled]:
    """Get cash collected vs billed comparison for last N periods."""
    return await dashboard_service.get_cash_vs_billed(
        tenant_id=current_user.tenant_id,
        periods=periods,
    )
