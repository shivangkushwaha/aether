
import asyncio
import json

from app.agent.graph import support_graph


async def test_agent(message: str):
    initial_state = {
        "message": message,
        "order_number": None,
        "order_data": None,
        "intent": None,
        "response": None,
        "history": [],
        "retrieved_context": [],
    }

    result = await support_graph.ainvoke(initial_state)

    print("\n" + "=" * 60)
    print(f"USER MESSAGE: {message}")
    print(f"DETECTED INTENT: {result.get('intent')}")
    print(f"ORDER DATA: {json.dumps(result.get('order_data'), indent=2, default=str)}")
    print(f"RAG CHUNKS: {len(result.get('retrieved_context', []))}")
    print(f"RESPONSE: {result.get('response')}")
    print("=" * 60)


async def main():
    test_messages = [
        "What is your refund policy?",
        "How long does shipping take?",
        "AETH-2026-0001",
    ]

    for message in test_messages:
        await test_agent(message)


if __name__ == "__main__":
    asyncio.run(main())
