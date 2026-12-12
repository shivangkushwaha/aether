
import asyncio
import json

from app.agent.graph import support_graph


async def test_rag(question: str):
    print("\n" + "=" * 70)
    print(f"CUSTOMER QUESTION: {question}")
    print("=" * 70)

    initial_state = {
        "message": question,
        "order_number": None,
        "order_data": None,
        "intent": None,
        "response": None,
        "history": [],
        "retrieved_context": [],
        "retrieval_scores": [],
        "retrieved_sources": [],
        "retrieval_status": None,
        "pending_ticket": None,
        "ticket_confirmation": None,
        "ticket_action": None,
    }

    result = await support_graph.ainvoke(initial_state)

    print("\nINTENT:")
    print(result.get("intent"))

    print("\nRETRIEVAL STATUS:")
    print(result.get("retrieval_status"))

    print("\nRETRIEVED KNOWLEDGE:")
    print(json.dumps(
        result.get("retrieved_context", []),
        indent=2,
        default=str,
    ))

    print("\nRESPONSE:")
    print(result.get("response"))

    print("\nSOURCES:")
    print(json.dumps(
        result.get("retrieved_sources", []),
        indent=2,
        default=str,
    ))


async def main():
    questions = [
        "What is your refund policy?",
        "How can I return a delivered product?",
        "How long does shipping take?",
    ]

    for question in questions:
        await test_rag(question)


if __name__ == "__main__":
    asyncio.run(main())
