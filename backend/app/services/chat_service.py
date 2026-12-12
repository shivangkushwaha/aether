
import logging
from uuid import uuid4

from app.agent.graph import support_graph
from app.db.database import AsyncSessionLocal
from app.services.conversation_service import (
    get_or_create_conversation,
)
from app.services.message_service import (
    save_message,
    get_conversation_history,
    get_pending_ticket,
)

logger = logging.getLogger(__name__)


async def process_chat(
    message: str,
    session_id: str | None = None,
) -> dict:

    # 1. Generate a session ID for a new conversation
    if not session_id:
        session_id = str(uuid4())

    async with AsyncSessionLocal() as db:

        # 2. Get or create conversation
        conversation = await get_or_create_conversation(
            db,
            session_id,
        )

        # 3. Load previous conversation history
        history = await get_conversation_history(
            db,
            conversation.id,
            limit=20,
        )

        # 4. Load pending ticket draft
        pending_ticket = await get_pending_ticket(
            db,
            conversation.id,
        )

        # 5. Save current customer message
        await save_message(
            db,
            conversation.id,
            "user",
            message,
        )

        # 6. Prepare LangGraph state
        initial_state = {
            "message": message,
            "order_number": None,
            "order_data": None,
            "intent": None,
            "response": None,
            "history": history,
            "retrieved_context": [],
            "pending_ticket": pending_ticket,
            "ticket_confirmation": None,
            "ticket_action": None,
        }

        # 7. Execute agent
        result = await support_graph.ainvoke(initial_state)

        response = result.get("response") or (
            "I'm sorry, I couldn't generate a response."
        )

        # 8. Extract unique knowledge sources
        sources = []
        seen_sources = set()

        for item in result.get("retrieved_context", []):
            source_name = item.get("source")

            if source_name and source_name not in seen_sources:
                seen_sources.add(source_name)

                sources.append({
                    "source": source_name,
                    "title": item.get("title"),
                    "similarity": item.get("similarity"),
                })

        # 9. Save assistant response and pending ticket state
        await save_message(
            db,
            conversation.id,
            "assistant",
            response,
            extra_data={
                "pending_ticket": result.get("pending_ticket"),
            },
        )

        logger.info(
            "Chat completed | session_id=%s | intent=%s | rag_chunks=%s",
            session_id,
            result.get("intent"),
            len(result.get("retrieved_context", [])),
        )

        return {
            "session_id": session_id,
            "conversation_id": str(conversation.id),
            "intent": result.get("intent"),
            "response": response,
            "order": result.get("order_data"),
            "sources": sources,
        }
