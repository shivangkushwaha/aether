
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Conversation


async def get_or_create_conversation(
    db: AsyncSession,
    session_id: str,
) -> Conversation:
    result = await db.execute(
        select(Conversation).where(
            Conversation.session_id == session_id
        )
    )

    conversation = result.scalar_one_or_none()

    if conversation:
        return conversation

    conversation = Conversation(
        session_id=session_id,
        channel="web",
        status="active",
    )

    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)

    return conversation
