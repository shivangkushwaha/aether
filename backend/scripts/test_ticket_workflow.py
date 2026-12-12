
import asyncio

from app.agent.graph import support_graph


def build_state(message: str, pending_ticket=None) -> dict:
    return {
        "message": message,
        "order_number": None,
        "order_data": None,
        "intent": None,
        "response": None,
        "history": [],
        "retrieved_context": [],
        "pending_ticket": pending_ticket,
        "ticket_confirmation": None,
        "ticket_action": None,
    }


async def main():
    print("\nTEST 1: Prepare ticket draft")

    draft_result = await support_graph.ainvoke(
        build_state(
            "I want to report a damaged product. "
            "My product arrived with a cracked screen."
        )
    )

    print("Intent:", draft_result.get("intent"))
    print("Pending ticket:", draft_result.get("pending_ticket"))
    print("Response:", draft_result.get("response"))

    assert draft_result.get("intent") == "create_ticket"
    assert draft_result.get("pending_ticket") is not None
    assert (
        draft_result["pending_ticket"]["status"]
        == "awaiting_confirmation"
    )

    print("\nTEST 1 PASSED")

    print("\nTEST 2: Confirm ticket draft")

    confirmation_result = await support_graph.ainvoke(
        build_state(
            "Yes",
            pending_ticket=draft_result["pending_ticket"],
        )
    )

    print("Intent:", confirmation_result.get("intent"))
    print("Response:", confirmation_result.get("response"))

    assert confirmation_result.get("intent") == "ticket_confirm"
    assert confirmation_result.get("pending_ticket") is not None
    assert "not been created yet" in (
        confirmation_result.get("response", "").lower()
    )

    print("\nTEST 2 PASSED")

    print("\nTEST 3: Cancel ticket draft")

    cancellation_result = await support_graph.ainvoke(
        build_state(
            "No",
            pending_ticket=confirmation_result["pending_ticket"],
        )
    )

    print("Intent:", cancellation_result.get("intent"))
    print("Pending ticket:", cancellation_result.get("pending_ticket"))
    print("Response:", cancellation_result.get("response"))

    assert cancellation_result.get("intent") == "ticket_cancel"
    assert cancellation_result.get("pending_ticket") is None

    print("\nTEST 3 PASSED")

    print("\nALL TICKET WORKFLOW TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
