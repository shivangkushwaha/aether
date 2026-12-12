
import logging
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.db.models import AuditLog, Refund
from app.schemas.refund_reconciliation import (
    RefundReconciliationRequest,
)

logger = logging.getLogger(__name__)


async def reconcile_refund(
    db: AsyncSession,
    refund_id: UUID,
    payload: RefundReconciliationRequest,
):
    try:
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

        if refund.status != "processing":
            raise AppException(
                "Only processing refunds can be reconciled",
                "REFUND_NOT_PROCESSING",
                409,
            )

        if payload.outcome == "succeeded":
            if not payload.transaction_id:
                raise AppException(
                    "Transaction ID is required for successful reconciliation",
                    "TRANSACTION_ID_REQUIRED",
                    422,
                )

            refund.status = "succeeded"
            refund.transaction_id = payload.transaction_id
            refund.executed_at = datetime.now(timezone.utc)
            refund.failure_reason = None

        else:
            refund.status = "execution_failed"
            refund.failure_reason = payload.reason

        db.add(
            AuditLog(
                actor_type="human",
                actor_id=payload.reviewed_by,
                action=f"refund.reconciled.{payload.outcome}",
                resource_type="refund",
                resource_id=str(refund.id),
                details={
                    "reason": payload.reason,
                    "transaction_id": payload.transaction_id,
                },
            )
        )

        await db.commit()

        logger.info(
            "Refund reconciled: refund_id=%s outcome=%s reviewer=%s",
            refund.id,
            payload.outcome,
            payload.reviewed_by,
        )

        return {
            "refund_id": str(refund.id),
            "status": refund.status,
            "transaction_id": refund.transaction_id,
            "executed_at": (
                refund.executed_at.isoformat()
                if refund.executed_at
                else None
            ),
            "reviewed_by": payload.reviewed_by,
        }

    except AppException:
        await db.rollback()
        raise

    except Exception:
        await db.rollback()
        logger.exception(
            "Refund reconciliation failed: refund_id=%s",
            refund_id,
        )
        raise AppException(
            "Refund reconciliation failed",
            "REFUND_RECONCILIATION_FAILED",
            500,
        )
