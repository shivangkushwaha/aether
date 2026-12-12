
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Message


async def save_message(
    db: AsyncSession,
    conversation_id,
    role: str,
    content: str,
    extra_data: dict | None = None,
) -> Message:
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        extra_data=extra_data,
    )

    db.add(message)
    await db.commit()
    await db.refresh(message)

    return message


async def get_conversation_history(
    db: AsyncSession,
    conversation_id,
    limit: int = 20,
) -> list[dict]:
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc(), Message.id.desc())
        .limit(limit)
    )

    messages = list(result.scalars().all())
    messages.reverse()

    return [
        {
            "role": message.role,
            "content": message.content,
        }
        for message in messages
    ]


async def get_pending_ticket(
    db: AsyncSession,
    conversation_id,
) -> dict | None:
    result = await db.execute(
        select(Message)
        .where(
            Message.conversation_id == conversation_id,
            Message.role == "assistant",
            Message.extra_data.is_not(None),
        )
        .order_by(Message.created_at.desc(), Message.id.desc())
        .limit(1)
    )

    latest_message = result.scalar_one_or_none()

    if not latest_message:
        return None

    return latest_message.extra_data.get("pending_ticket")