"""
Payment gateway service for Paystack, Flutterwave integration.
"""
import hashlib
import hmac
from decimal import Decimal
from typing import Any, List, Optional
from uuid import UUID

import httpx

from app.core.config import settings
from app.services.tenant import TenantService


class PaymentGatewayService:
    """Service for payment gateway operations."""

    def __init__(self, tenant_service: TenantService):
        self.tenant_service = tenant_service

    async def is_gateway_enabled(
        self,
        tenant_id: UUID,
        gateway: str,
    ) -> bool:
        """Check if payment gateway is enabled for tenant."""
        feature_key = f"payment_{gateway}"
        return await self.tenant_service.is_feature_enabled(tenant_id, feature_key)

    async def get_enabled_gateways(self, tenant_id: UUID) -> List[str]:
        """Get list of enabled payment gateways."""
        gateways = ["paystack", "flutterwave", "stripe"]
        enabled = []
        for gw in gateways:
            if await self.is_gateway_enabled(tenant_id, gw):
                enabled.append(gw)
        return enabled

    async def initiate_payment(
        self,
        tenant_id: UUID,
        invoice_id: UUID,
        amount: Decimal,
        gateway: str,
        email: str,
        callback_url: Optional[str] = None,
    ) -> dict:
        """Initiate payment through specified gateway."""
        if gateway == "paystack":
            return await self._initiate_paystack(
                tenant_id, invoice_id, amount, email, callback_url
            )
        elif gateway == "flutterwave":
            return await self._initiate_flutterwave(
                tenant_id, invoice_id, amount, email, callback_url
            )
        else:
            raise ValueError(f"Unsupported gateway: {gateway}")

    async def _initiate_paystack(
        self,
        tenant_id: UUID,
        invoice_id: UUID,
        amount: Decimal,
        email: str,
        callback_url: Optional[str],
    ) -> dict:
        """Initialize Paystack transaction."""
        # Get tenant-specific Paystack keys or use default
        secret_key = await self._get_gateway_key(tenant_id, "paystack", "secret")
        
        if not secret_key:
            raise ValueError("Paystack not configured for this tenant")

        reference = f"APEX-{invoice_id}-{int(amount * 100)}"
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.paystack.co/transaction/initialize",
                json={
                    "email": email,
                    "amount": int(amount * 100),  # Paystack uses kobo/cents
                    "reference": reference,
                    "callback_url": callback_url,
                    "metadata": {
                        "invoice_id": str(invoice_id),
                        "tenant_id": str(tenant_id),
                    },
                },
                headers={
                    "Authorization": f"Bearer {secret_key}",
                    "Content-Type": "application/json",
                },
            )
            data = response.json()

        if not data.get("status"):
            raise ValueError(data.get("message", "Payment initialization failed"))

        return {
            "reference": reference,
            "authorization_url": data["data"]["authorization_url"],
            "access_code": data["data"]["access_code"],
            "gateway": "paystack",
        }

    async def _initiate_flutterwave(
        self,
        tenant_id: UUID,
        invoice_id: UUID,
        amount: Decimal,
        email: str,
        callback_url: Optional[str],
    ) -> dict:
        """Initialize Flutterwave transaction."""
        secret_key = await self._get_gateway_key(tenant_id, "flutterwave", "secret")
        
        if not secret_key:
            raise ValueError("Flutterwave not configured for this tenant")

        reference = f"APEX-{invoice_id}-{int(amount * 100)}"

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.flutterwave.com/v3/payments",
                json={
                    "tx_ref": reference,
                    "amount": float(amount),
                    "currency": "NGN",  # Get from tenant settings
                    "redirect_url": callback_url,
                    "customer": {
                        "email": email,
                    },
                    "meta": {
                        "invoice_id": str(invoice_id),
                        "tenant_id": str(tenant_id),
                    },
                },
                headers={
                    "Authorization": f"Bearer {secret_key}",
                    "Content-Type": "application/json",
                },
            )
            data = response.json()

        if data.get("status") != "success":
            raise ValueError(data.get("message", "Payment initialization failed"))

        return {
            "reference": reference,
            "authorization_url": data["data"]["link"],
            "access_code": None,
            "gateway": "flutterwave",
        }

    async def verify_payment(
        self,
        tenant_id: UUID,
        reference: str,
        gateway: str,
    ) -> dict:
        """Verify payment after callback."""
        if gateway == "paystack":
            return await self._verify_paystack(tenant_id, reference)
        elif gateway == "flutterwave":
            return await self._verify_flutterwave(tenant_id, reference)
        else:
            raise ValueError(f"Unsupported gateway: {gateway}")

    async def _verify_paystack(
        self,
        tenant_id: UUID,
        reference: str,
    ) -> dict:
        """Verify Paystack transaction."""
        secret_key = await self._get_gateway_key(tenant_id, "paystack", "secret")

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.paystack.co/transaction/verify/{reference}",
                headers={
                    "Authorization": f"Bearer {secret_key}",
                },
            )
            data = response.json()

        if not data.get("status"):
            return {
                "status": "failed",
                "reference": reference,
                "amount": Decimal(0),
                "gateway": "paystack",
                "message": data.get("message", "Verification failed"),
            }

        tx_data = data["data"]
        return {
            "status": tx_data["status"],
            "reference": reference,
            "amount": Decimal(tx_data["amount"]) / 100,
            "gateway": "paystack",
            "message": "Payment verified" if tx_data["status"] == "success" else "Payment failed",
        }

    async def _verify_flutterwave(
        self,
        tenant_id: UUID,
        reference: str,
    ) -> dict:
        """Verify Flutterwave transaction."""
        secret_key = await self._get_gateway_key(tenant_id, "flutterwave", "secret")

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.flutterwave.com/v3/transactions/verify_by_reference?tx_ref={reference}",
                headers={
                    "Authorization": f"Bearer {secret_key}",
                },
            )
            data = response.json()

        if data.get("status") != "success":
            return {
                "status": "failed",
                "reference": reference,
                "amount": Decimal(0),
                "gateway": "flutterwave",
                "message": data.get("message", "Verification failed"),
            }

        tx_data = data["data"]
        return {
            "status": tx_data["status"],
            "reference": reference,
            "amount": Decimal(tx_data["amount"]),
            "gateway": "flutterwave",
            "message": "Payment verified" if tx_data["status"] == "successful" else "Payment failed",
        }

    async def verify_paystack_signature(
        self,
        body: bytes,
        signature: Optional[str],
    ) -> bool:
        """Verify Paystack webhook signature."""
        if not signature:
            return False
        # Use global secret for webhook verification
        secret = settings.paystack_secret_key if hasattr(settings, 'paystack_secret_key') else ""
        expected = hmac.new(
            secret.encode(),
            body,
            hashlib.sha512,
        ).hexdigest()
        return hmac.compare_digest(expected, signature)

    async def verify_flutterwave_signature(
        self,
        signature: Optional[str],
    ) -> bool:
        """Verify Flutterwave webhook signature."""
        if not signature:
            return False
        secret = settings.flutterwave_webhook_secret if hasattr(settings, 'flutterwave_webhook_secret') else ""
        return signature == secret

    async def handle_paystack_webhook(self, payload: dict) -> None:
        """Handle Paystack webhook event."""
        event = payload.get("event")
        data = payload.get("data", {})

        if event == "charge.success":
            # Record payment
            metadata = data.get("metadata", {})
            invoice_id = metadata.get("invoice_id")
            amount = Decimal(data.get("amount", 0)) / 100

            # TODO: Record payment in database
            # await self.finance_service.record_gateway_payment(...)

    async def handle_flutterwave_webhook(self, payload: dict) -> None:
        """Handle Flutterwave webhook event."""
        event = payload.get("event")
        data = payload.get("data", {})

        if event == "charge.completed":
            meta = data.get("meta", {})
            invoice_id = meta.get("invoice_id")
            amount = Decimal(data.get("amount", 0))

            # TODO: Record payment in database

    async def get_transaction_history(
        self,
        tenant_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> List[dict]:
        """Get payment transaction history."""
        # TODO: Query from payments table filtered by gateway
        return []

    async def _get_gateway_key(
        self,
        tenant_id: UUID,
        gateway: str,
        key_type: str,
    ) -> Optional[str]:
        """Get gateway API key from tenant settings."""
        setting = await self.tenant_service.get_setting(
            tenant_id,
            f"{gateway}_{key_type}_key",
        )
        if setting:
            return setting.get("value")
        
        # Fallback to global settings
        if gateway == "paystack" and key_type == "secret":
            return getattr(settings, "paystack_secret_key", None)
        elif gateway == "flutterwave" and key_type == "secret":
            return getattr(settings, "flutterwave_secret_key", None)
        
        return None


async def get_payment_service() -> PaymentGatewayService:
    """Dependency to get payment service."""
    from app.services.tenant import get_tenant_service
    async for tenant_service in get_tenant_service():
        yield PaymentGatewayService(tenant_service)
