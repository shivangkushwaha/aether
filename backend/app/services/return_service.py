
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Order, ReturnRequest
from app.core.exceptions import AppException

RETURN_WINDOW_DAYS = 30


async def get_customer_order(
    db: AsyncSession,
    order_number: str,
    customer_id: UUID,
):
    query = (
        select(Order)
        .where(Order.order_number == order_number)
        .options(selectinload(Order.return_requests))
    )

    result = await db.execute(query)
    order = result.scalar_one_or_none()

    if not order:
        return None

    if order.customer_id != customer_id:
        raise AppException(
            message="You cannot access another customer's order",
            code="FORBIDDEN",
            status_code=403,
        )

    return order


async def check_return_eligibility(
    db: AsyncSession,
    order_number: str,
    customer_id: UUID,
):
    order = await get_customer_order(
        db=db,
        order_number=order_number,
        customer_id=customer_id,
    )

    if not order:
        return None

    now = datetime.now(timezone.utc)

    deadline = order.created_at + timedelta(
        days=RETURN_WINDOW_DAYS
    )

    reasons = []

    if order.status.lower() != "delivered":
        reasons.append("Order has not been delivered")

    if now > deadline:
        reasons.append("Return window has expired")

    if order.return_requests:
        reasons.append("A return request already exists")

    return {
        "order_number": order.order_number,
        "eligible": len(reasons) == 0,
        "reasons": reasons,
        "return_window_days": RETURN_WINDOW_DAYS,
        "order_status": order.status,
        "order_created_at": order.created_at,
        "return_deadline": deadline,
    }


async def create_return_request(
    db: AsyncSession,
    order_number: str,
    reason: str,
    customer_id: UUID,
):
    order = await get_customer_order(
        db=db,
        order_number=order_number,
        customer_id=customer_id,
    )

    if not order:
        raise AppException(
            message="Order not found",
            code="ORDER_NOT_FOUND",
            status_code=404,
        )

    eligibility = await check_return_eligibility(
        db=db,
        order_number=order_number,
        customer_id=customer_id,
    )

    if not eligibility["eligible"]:
        raise AppException(
            message="Order is not eligible for return",
            code="RETURN_NOT_ELIGIBLE",
            status_code=409,
            details={"reasons": eligibility["reasons"]},
        )

    return_request = ReturnRequest(
        order_id=order.id,
        customer_id=customer_id,
        reason=reason,
        status="requested",
    )

    db.add(return_request)
    await db.commit()
    await db.refresh(return_request)

    return return_request
