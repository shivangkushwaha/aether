from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Customer, SupportTicket


async def get_customer_by_email(
    db: AsyncSession,
    email: str,
):
    query = (
        select(Customer)
        .where(Customer.email == email)
        .options(selectinload(Customer.orders))
    )

    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_customer_tickets(
    db: AsyncSession,
    customer_id,
):
    query = (
        select(SupportTicket)
        .where(SupportTicket.customer_id == customer_id)
        .order_by(SupportTicket.created_at.desc())
    )

    result = await db.execute(query)
    return result.scalars().all()