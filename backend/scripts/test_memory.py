
import asyncio
from uuid import uuid4

from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import Conversation
from app.services.conversation_service import get_or_create_conversation
from app.services.message_service import (
    save_message,
    get_conversation_history,
)


async def main():
    session_id = f"memory-test-{uuid4()}"

    async with AsyncSessionLocal() as db:
        # Create conversation
        conversation = await get_or_create_conversation(
            db, session_id
        )

        print("Conversation created:", conversation.id)

        # Save two messages
        await save_message(
            db,
            conversation.id,
            "user",
            "Where is my order?",
        )

        await save_message(
            db,
            conversation.id,
            "assistant",
            "Please share your order number.",
        )

        # Retrieve conversation history
        history = await get_conversation_history(
            db, conversation.id
        )

        print("\nConversation history:")

        for message in history:
            print(f"{message['role']}: {message['content']}")

        # Verify the same session returns the same conversation
        existing = await get_or_create_conversation(
            db, session_id
        )

        print(
            "\nSame conversation reused:",
            existing.id == conversation.id,
        )


if __name__ == "__main__":
    asyncio.run(main())

