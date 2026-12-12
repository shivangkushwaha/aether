
import asyncio
from uuid import uuid4

from sqlalchemy import func, select

from app.db.database import AsyncSessionLocal
from app.db.models import SupportTicket
from app.services.chat_service import process_chat


async def get_ticket_count() -> int:
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(func.count()).select_from(SupportTicket)
        )
        return result.scalar_one()


async def main():
    session_id = f"ticket-test-{uuid4()}"

    tickets_before = await get_ticket_count()

    print("\nTEST 1: Create ticket draft through chat service")

    first = await process_chat(
        message=(
            "I want to report a damaged product. "
            "My product arrived with a cracked screen."
        ),
        session_id=session_id,
    )

    print("Intent:", first.get("intent"))
    print("Response:", first.get("response"))

    assert first.get("intent") == "create_ticket"

    print("\nTEST 1 PASSED")

    print("\nTEST 2: Confirm using a separate chat request")

    second = await process_chat(
        message="Yes",
        session_id=session_id,
    )

    print("Intent:", second.get("intent"))
    print("Response:", second.get("response"))

    assert second.get("intent") == "ticket_confirm"
    assert "not been created yet" in (
        second.get("response", "").lower()
    )

    print("\nTEST 2 PASSED")

    print("\nTEST 3: Cancel using another chat request")

    third = await process_chat(
        message="No",
        session_id=session_id,
    )

    print("Intent:", third.get("intent"))
    print("Response:", third.get("response"))

    assert third.get("intent") == "ticket_cancel"

    print("\nTEST 3 PASSED")

    tickets_after = await get_ticket_count()

    print("\nDatabase ticket count before:", tickets_before)
    print("Database ticket count after:", tickets_after)

    assert tickets_before == tickets_after

    print("\nALL TICKET PERSISTENCE TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
