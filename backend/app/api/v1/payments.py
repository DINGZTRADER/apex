"""
Payment gateway integration endpoints.
"""
from decimal import Decimal
from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel

from app.api.v1.deps import get_current_user, get_current_student, CurrentUser
from app.services.payment import PaymentGatewayService, get_payment_service

router = APIRouter()


class InitiatePaymentRequest(BaseModel):
    """Initiate payment request."""
    invoice_id: UUID
    amount: Decimal
    gateway: str  # paystack, flutterwave, stripe
    callback_url: Optional[str] = None


class PaymentInitResponse(BaseModel):
    """Payment initialization response."""
    reference: str
    authorization_url: str
    access_code: Optional[str] = None
    gateway: str


class VerifyPaymentRequest(BaseModel):
    """Verify payment request."""
    reference: str
    gateway: str


class PaymentVerifyResponse(BaseModel):
    """Payment verification response."""
    status: str
    reference: str
    amount: Decimal
    gateway: str
    message: str


class PaystackWebhookPayload(BaseModel):
    """Paystack webhook payload."""
    event: str
    data: dict


class FlutterwaveWebhookPayload(BaseModel):
    """Flutterwave webhook payload."""
    event: str
    data: dict


@router.post("/initiate", response_model=PaymentInitResponse)
async def initiate_payment(
    request: InitiatePaymentRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_student)],
    payment_service: Annotated[PaymentGatewayService, Depends(get_payment_service)],
) -> PaymentInitResponse:
    """
    Initiate a payment through specified gateway.
    
    Supported gateways: paystack, flutterwave, stripe
    """
    # Validate gateway is enabled for tenant
    if not await payment_service.is_gateway_enabled(
        tenant_id=current_user.tenant_id,
        gateway=request.gateway,
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Payment gateway '{request.gateway}' is not enabled",
        )
    
    return await payment_service.initiate_payment(
        tenant_id=current_user.tenant_id,
        invoice_id=request.invoice_id,
        amount=request.amount,
        gateway=request.gateway,
        email=current_user.email,
        callback_url=request.callback_url,
    )


@router.post("/verify", response_model=PaymentVerifyResponse)
async def verify_payment(
    request: VerifyPaymentRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_student)],
    payment_service: Annotated[PaymentGatewayService, Depends(get_payment_service)],
) -> PaymentVerifyResponse:
    """
    Verify a payment after gateway callback.
    
    Call this after user returns from payment gateway to confirm
    the payment was successful.
    """
    return await payment_service.verify_payment(
        tenant_id=current_user.tenant_id,
        reference=request.reference,
        gateway=request.gateway,
    )


@router.get("/gateways")
async def list_available_gateways(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    payment_service: Annotated[PaymentGatewayService, Depends(get_payment_service)],
) -> dict:
    """List available payment gateways for tenant."""
    gateways = await payment_service.get_enabled_gateways(
        tenant_id=current_user.tenant_id,
    )
    return {"gateways": gateways}


# ============ Webhook Endpoints (Server-to-Server) ============

@router.post("/webhooks/paystack")
async def paystack_webhook(
    request: Request,
    payment_service: Annotated[PaymentGatewayService, Depends(get_payment_service)],
) -> dict:
    """
    Paystack webhook endpoint.
    
    Handles payment confirmation events from Paystack.
    """
    # Verify signature
    signature = request.headers.get("x-paystack-signature")
    body = await request.body()
    
    if not await payment_service.verify_paystack_signature(body, signature):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid signature",
        )
    
    payload = await request.json()
    await payment_service.handle_paystack_webhook(payload)
    
    return {"status": "ok"}


@router.post("/webhooks/flutterwave")
async def flutterwave_webhook(
    request: Request,
    payment_service: Annotated[PaymentGatewayService, Depends(get_payment_service)],
) -> dict:
    """
    Flutterwave webhook endpoint.
    
    Handles payment confirmation events from Flutterwave.
    """
    # Verify signature
    signature = request.headers.get("verif-hash")
    
    if not await payment_service.verify_flutterwave_signature(signature):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid signature",
        )
    
    payload = await request.json()
    await payment_service.handle_flutterwave_webhook(payload)
    
    return {"status": "ok"}


@router.get("/history")
async def get_payment_history(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    payment_service: Annotated[PaymentGatewayService, Depends(get_payment_service)],
    limit: int = 50,
    offset: int = 0,
) -> dict:
    """Get payment transaction history (admin)."""
    transactions = await payment_service.get_transaction_history(
        tenant_id=current_user.tenant_id,
        limit=limit,
        offset=offset,
    )
    return {"transactions": transactions}
