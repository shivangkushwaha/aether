
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Customer, SupportTicket


async def create_support_ticket(
    db: AsyncSession,
    customer_id: UUID,
    subject: str,
    description: str,
    priority: str = "medium",
) -> SupportTicket:
    """
    Create a support ticket for an existing active customer.
    customer_id must come from a trusted identity source.
    """

    customer_result = await db.execute(
        select(Customer).where(
            Customer.id == customer_id,
            Customer.is_active.is_(True),
        )
    )

    customer = customer_result.scalar_one_or_none()

    if not customer:
        raise ValueError("Active customer not found")

    ticket = SupportTicket(
        customer_id=customer.id,
        subject=subject.strip(),
        description=description.strip(),
        status="open",
        priority=priority,
    )

    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)

    return ticket


async def get_customer_tickets(
    db: AsyncSession,
    customer_id: UUID,
) -> list[SupportTicket]:
    result = await db.execute(
        select(SupportTicket)
        .where(SupportTicket.customer_id == customer_id)
        .order_by(SupportTicket.created_at.desc())
    )

    return list(result.scalars().all())
