from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.services.refund_service import prepare_refund
from app.schemas.responses import success_response

router = APIRouter(
    prefix="/refunds",
    tags=["Refunds"],
)


@router.post("/prepare/{order_number}")
async def prepare_order_refund(
    order_number: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    result = await prepare_refund(
        db=db,
        order_number=order_number,
    )

    return success_response(
        data=result,
        message="Refund prepared and submitted for human approval",
        request=request,
    )