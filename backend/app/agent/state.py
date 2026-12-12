
from typing import TypedDict


class SupportState(TypedDict):
    message: str
    order_number: str | None
    order_data: dict | None
    intent: str | None
    response: str | None
    history: list[dict]
    retrieved_context: list[dict]

    # Ticket workflow
    pending_ticket: dict | None
    ticket_confirmation: str | None
    ticket_action: str | None
