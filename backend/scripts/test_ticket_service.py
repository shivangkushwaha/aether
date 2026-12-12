
import asyncio

from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import Customer
from app.services.ticket_service import (
    create_support_ticket,
    get_customer_tickets,
)


async def main():
    async with AsyncSessionLocal() as db:
        # Find an existing active customer from seed data.
        result = await db.execute(
            select(Customer)
            .where(Customer.is_active.is_(True))
            .limit(1)
        )

        customer = result.scalar_one_or_none()

        if not customer:
            print("No active customer found. Please check seed data.")
            return

        print(f"Testing with customer: {customer.full_name}")

        # Create a test support ticket.
        ticket = await create_support_ticket(
            db=db,
            customer_id=customer.id,
            subject="Test delivery support request",
            description=(
                "This is a test ticket created to verify "
                "the AETHER ticket service."
            ),
            priority="medium",
        )

        print("\nTicket created successfully!")
        print(f"Ticket ID: {ticket.id}")
        print(f"Subject: {ticket.subject}")
        print(f"Status: {ticket.status}")
        print(f"Priority: {ticket.priority}")

        # Retrieve tickets for the same customer.
        tickets = await get_customer_tickets(
            db=db,
            customer_id=customer.id,
        )

        print(f"\nTotal tickets for customer: {len(tickets)}")

        # Verify the newly created ticket is present.
        assert any(item.id == ticket.id for item in tickets)

        print("Ticket retrieval test passed!")
        print("AETHER ticket service test completed successfully.")


if __name__ == "__main__":
    asyncio.run(main())
