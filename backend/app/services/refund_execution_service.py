
import logging
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.db.models import (
    ApprovalRequest,
    AuditLog,
    Payment,
    Refund,
)
from app.services.payment_gateway import MockPaymentGateway

logger = logging.getLogger(__name__)


async def execute_refund(
    db: AsyncSession,
    refund_id: UUID,
):
    logger.info(
        "Refund execution requested: refund_id=%s",
        refund_id,
    )

    try:
        # Lock refund row to prevent concurrent execution.
        result = await db.execute(
            select(Refund)
            .where(Refund.id == refund_id)
            .with_for_update()
        )
        refund = result.scalar_one_or_none()

        if not refund:
            raise AppException(
                "Refund not found",
                "REFUND_NOT_FOUND",
                404,
            )

        if refund.status == "succeeded":
            raise AppException(
                "Refund has already been executed",
                "REFUND_ALREADY_EXECUTED",
                409,
            )

        if refund.status == "processing":
            raise AppException(
                "Refund is already processing or requires reconciliation",
                "REFUND_PROCESSING",
                409,
            )

        if refund.status != "approved":
            raise AppException(
                "Only approved refunds can be executed",
                "REFUND_NOT_APPROVED",
                409,
            )

        # Verify human approval.
        result = await db.execute(
            select(ApprovalRequest).where(
                ApprovalRequest.action_type == "refund.issue",
                ApprovalRequest.status == "approved",
                ApprovalRequest.payload["refund_id"].as_string()
                == str(refund.id),
            )
        )
        approval = result.scalar_one_or_none()

        if not approval:
            raise AppException(
                "Approved human decision not found",
                "APPROVAL_NOT_FOUND",
                409,
            )

        # Verify original payment.
        result = await db.execute(
            select(Payment)
            .where(Payment.id == refund.payment_id)
            .with_for_update()
        )
        payment = result.scalar_one_or_none()

        if not payment or payment.status != "successful":
            raise AppException(
                "Successful original payment not found",
                "PAYMENT_NOT_ELIGIBLE",
                409,
            )

        if refund.amount <= 0 or refund.amount > payment.amount:
            raise AppException(
                "Refund amount is invalid",
                "INVALID_REFUND_AMOUNT",
                409,
            )

        logger.info(
            "Original payment verified: payment_id=%s currency=%s",
            payment.id,
            payment.currency,
        )

        # Persist processing state before gateway interaction.
        refund.status = "processing"
        refund.failure_reason = None

        await db.commit()

        logger.info(
            "Refund execution started: refund_id=%s amount=%s",
            refund.id,
            refund.amount,
        )

        # Mock gateway only: no real money is transferred.
        gateway = MockPaymentGateway()

        gateway_result = await gateway.refund(
            amount=refund.amount,
            currency=payment.currency,
            idempotency_key=refund.idempotency_key,
        )

        if gateway_result["status"] != "succeeded":
            raise RuntimeError(
                "Gateway did not confirm refund success"
            )

        # Record confirmed success in a new transaction.
        result = await db.execute(
            select(Refund)
            .where(Refund.id == refund_id)
            .with_for_update()
        )
        refund = result.scalar_one()

        refund.status = "succeeded"
        refund.transaction_id = gateway_result["transaction_id"]
        refund.executed_at = datetime.now(timezone.utc)
        refund.failure_reason = None

        db.add(
            AuditLog(
                actor_type="system",
                actor_id="aether-refund-executor",
                action="refund.executed",
                resource_type="refund",
                resource_id=str(refund.id),
                details={
                    "transaction_id": refund.transaction_id,
                    "amount": str(refund.amount),
                    "currency": payment.currency,
                    "gateway": "mock",
                },
            )
        )

        await db.commit()

        logger.info(
            "Refund executed successfully: refund_id=%s transaction_id=%s",
            refund.id,
            refund.transaction_id,
        )

        return {
            "refund_id": str(refund.id),
            "status": refund.status,
            "transaction_id": refund.transaction_id,
            "amount": str(refund.amount),
            "currency": payment.currency,
            "executed_at": refund.executed_at.isoformat(),
            "gateway_message": gateway_result["message"],
        }

    except AppException:
        await db.rollback()
        raise

    except Exception as exc:
        await db.rollback()

        logger.exception(
            "Refund execution failed: refund_id=%s",
            refund_id,
        )

        # Do not automatically reset processing to approved:
        # the gateway outcome may be uncertain.
        result = await db.execute(
            select(Refund)
            .where(Refund.id == refund_id)
            .with_for_update()
        )
        failed_refund = result.scalar_one_or_none()

        if failed_refund and failed_refund.status == "processing":
            failed_refund.failure_reason = (
                "Gateway outcome requires reconciliation: "
                f"{type(exc).__name__}"
            )

            db.add(
                AuditLog(
                    actor_type="system",
                    actor_id="aether-refund-executor",
                    action="refund.execution_uncertain",
                    resource_type="refund",
                    resource_id=str(refund_id),
                    details={
                        "error_type": type(exc).__name__,
                        "reconciliation_required": True,
                    },
                )
            )

            await db.commit()
        else:
            await db.rollback()

        raise AppException(
            "Refund execution failed or requires reconciliation",
            "REFUND_EXECUTION_UNCERTAIN",
            502,
        ) from exc
