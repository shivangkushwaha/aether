
import logging
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.responses import success_response
from app.schemas.refund_reconciliation import (
    RefundReconciliationRequest,
)
from app.services.refund_reconciliation_service import (
    reconcile_refund,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/refunds",
    tags=["Refund Reconciliation"],
)


@router.post("/{refund_id}/reconcile")
async def reconcile_refund_endpoint(
    refund_id: UUID,
    payload: RefundReconciliationRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    logger.info(
        "Refund reconciliation requested: refund_id=%s",
        refund_id,
    )

    result = await reconcile_refund(
        db=db,
        refund_id=refund_id,
        payload=payload,
    )

    return success_response(
        data=result,
        message="Refund reconciliation completed",
        request=request,
    )
