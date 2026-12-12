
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
from app.schemas.responses import success_response
from app.services.refund_execution_service import execute_refund

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/refunds",
    tags=["Refund Execution"],
)


@router.post(
    "/{refund_id}/execute",
    dependencies=[Depends(require_permission("refund.execute"))],
)
async def execute_refund_endpoint(
    refund_id: UUID,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.user_type == "customer":
        from app.core.exceptions import AppException

        raise AppException(
            message="Staff access required",
            code="STAFF_ACCESS_REQUIRED",
            status_code=403,
        )

    logger.info(
        "Refund execution API called: refund_id=%s actor_id=%s",
        refund_id,
        current_user.id,
    )

    result = await execute_refund(
        db=db,
        refund_id=refund_id,
    )

    return success_response(
        data=result,
        message="Refund executed successfully",
        request=request,
    )
