
from decimal import Decimal
from typing import Protocol, TypedDict


class RefundGatewayResult(TypedDict):
    status: str
    transaction_id: str
    message: str


class PaymentGateway(Protocol):
    async def refund(
        self,
        *,
        amount: Decimal,
        currency: str,
        idempotency_key: str,
    ) -> RefundGatewayResult:
        ...


class MockPaymentGateway:
    """Simulates a refund. It never contacts a real payment provider."""

    async def refund(
        self,
        *,
        amount: Decimal,
        currency: str,
        idempotency_key: str,
    ) -> RefundGatewayResult:

        if amount <= 0:
            raise ValueError("Refund amount must be greater than zero")

        return {
            "status": "succeeded",
            "transaction_id": f"mock_{idempotency_key}",
            "message": (
                f"Mock refund of {currency} {amount} completed. "
                "No real money was transferred."
            ),
        }
