
from typing import TypedDict, Literal


class SupportState(TypedDict):
    message: str
    order_number: str | None
    order_data: dict | None
    intent: str | None
    response: str | None
    history: list[dict]

    # RAG workflow
    retrieved_context: list[dict]
    retrieval_scores: list[float]
    retrieved_sources: list[dict]
    retrieval_status: Literal[
        "pending",
        "found",
        "not_found",
        "error",
    ] | None

    # Ticket workflow
    pending_ticket: dict | None
    ticket_confirmation: str | None
    ticket_action: str | None
