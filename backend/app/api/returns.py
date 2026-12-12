from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.services.return_service import check_return_eligibility
from app.schemas.responses import success_response
from app.core.exceptions import AppException

from app.schemas.returns import ReturnRequestCreate
from app.services.return_service import create_return_request

router = APIRouter(prefix="/returns", tags=["Returns"])


@router.get("/eligibility/{order_number}")
async def return_eligibility(
    order_number: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    result = await check_return_eligibility(
        db=db,
        order_number=order_number,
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

@router.post("/{order_number}")
async def submit_return_request(
    order_number: str,
    payload: ReturnRequestCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    return_request = await create_return_request(
        db=db,
        order_number=order_number,
        reason=payload.reason,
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