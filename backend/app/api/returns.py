
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.models import Customer
from app.core.dependencies import (
    get_current_customer,
    require_permission,
)
from app.services.return_service import (
    check_return_eligibility,
    create_return_request,
)
from app.schemas.responses import success_response
from app.core.exceptions import AppException
from app.schemas.returns import ReturnRequestCreate

router = APIRouter(prefix="/returns", tags=["Returns"])


@router.get(
    "/eligibility/{order_number}",
    dependencies=[Depends(require_permission("return.read"))],
)
async def return_eligibility(
    order_number: str,
    request: Request,
    current_customer: Customer = Depends(get_current_customer),
    db: AsyncSession = Depends(get_db),
):
    result = await check_return_eligibility(
        db=db,
        order_number=order_number,
        customer_id=current_customer.id,
    )

    if result is None:
        raise AppException(
            message="Order not found",
            code="ORDER_NOT_FOUND",
            status_code=404,
        )

    return success_response(
        data=result,
        message="Return eligibility checked successfully",
        request=request,
    )


@router.post(
    "/{order_number}",
    dependencies=[Depends(require_permission("return.create"))],
)
async def submit_return_request(
    order_number: str,
    payload: ReturnRequestCreate,
    request: Request,
    current_customer: Customer = Depends(get_current_customer),
    db: AsyncSession = Depends(get_db),
):
    return_request = await create_return_request(
        db=db,
        order_number=order_number,
        reason=payload.reason,
        customer_id=current_customer.id,
    )

    data = {
        "id": str(return_request.id),
        "order_id": str(return_request.order_id),
        "customer_id": str(return_request.customer_id),
        "reason": return_request.reason,
        "status": return_request.status,
        "created_at": return_request.created_at,
    }

    return success_response(
        data=data,
        message="Return request submitted successfully",
        request=request,
    )
