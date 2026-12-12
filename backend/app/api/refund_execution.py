
import logging
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.responses import success_response
from app.services.refund_execution_service import execute_refund

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/refunds",
    tags=["Refund Execution"],
)


@router.post("/{refund_id}/execute")
async def execute_refund_endpoint(
    refund_id: UUID,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    logger.info(
        "Refund execution API called: refund_id=%s",
        refund_id,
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
