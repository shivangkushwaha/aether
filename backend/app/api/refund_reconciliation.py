
import logging

from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.models import User
from app.core.dependencies import (
    get_current_user,
    require_permission,
)
from app.core.exceptions import AppException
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
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_permission("refund.reconcile")
    ),
):
    if current_user.user_type == "customer":
        raise AppException(
            "Customers cannot reconcile refunds",
            "FORBIDDEN",
            403,
        )

    result = await reconcile_refund(
        db=db,
        refund_id=refund_id,
        payload=payload,
        reviewed_by=str(current_user.id),
    )

    return success_response(
        data=result,
        message="Refund reconciled successfully",
    )
