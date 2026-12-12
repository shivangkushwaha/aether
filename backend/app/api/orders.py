from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.services.order_service import get_order_by_number
from app.schemas.responses import success_response
from app.core.exceptions import AppException

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("/{order_number}")
async def read_order(
    order_number: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    order = await get_order_by_number(db, order_number)

    if not order:
        raise AppException(
            message="Order not found",
            code="ORDER_NOT_FOUND",
            status_code=404,
        )

    data = {
        "order_number": order.order_number,
        "status": order.status,
        "total_amount": order.total_amount,
        "created_at": order.created_at,
        "customer": {
            "name": order.customer.full_name,
            "email": order.customer.email,
        },
        "payments": [
            {
                "amount": payment.amount,
                "method": payment.payment_method,
                "status": payment.status,
            }
            for payment in order.payments
        ],
        "shipments": [
            {
                "carrier": shipment.carrier,
                "tracking_number": shipment.tracking_number,
                "status": shipment.status,
                "estimated_delivery": shipment.estimated_delivery,
            }
            for shipment in order.shipments
        ],
    }

    return success_response(
        data=data,
        message="Order retrieved successfully",
        request=request,
    )