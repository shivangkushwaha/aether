
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.models import Customer
from app.core.dependencies import (
    get_current_customer,
    require_permission,
)
from app.services.refund_service import prepare_refund
from app.schemas.responses import success_response

router = APIRouter(
    prefix="/refunds",
    tags=["Refunds"],
)


@router.post(
    "/prepare/{order_number}",
    dependencies=[Depends(require_permission("refund.prepare"))],
)
async def prepare_order_refund(
    order_number: str,
    request: Request,
    current_customer: Customer = Depends(get_current_customer),
    db: AsyncSession = Depends(get_db),
):
    result = await prepare_refund(
        db=db,
        order_number=order_number,
        customer_id=current_customer.id,
    )

    return success_response(
        data=result,
        message="Refund prepared and submitted for human approval",
        request=request,
    )
