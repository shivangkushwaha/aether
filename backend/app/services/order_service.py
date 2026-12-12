
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Order


async def get_order_by_number(
    db: AsyncSession,
    order_number: str,
):
    query = (
        select(Order)
        .where(Order.order_number == order_number)
        .options(
            selectinload(Order.customer),
            selectinload(Order.payments),
            selectinload(Order.shipments),
        )
    )

    result = await db.execute(query)
    return result.scalar_one_or_none()
