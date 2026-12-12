
import asyncio

from app.db.database import AsyncSessionLocal
from app.rag.retrieval_service import search_knowledge


async def main():
    test_queries = [
        "What is your refund policy?",
        "How long does shipping take?",
        "What is the return eligibility period?",
        "How can I track my order?",
        "Who won the football world cup?",
    ]

    async with AsyncSessionLocal() as db:
        for query in test_queries:
            print("\n" + "=" * 60)
            print(f"QUERY: {query}")

            results = await search_knowledge(
                db,
                query=query,
                top_k=3,
            )

            for index, item in enumerate(results, start=1):
                print(
                    f"{index}. {item['source']} | "
                    f"Similarity: {item['similarity']}"
                )


if __name__ == "__main__":
    asyncio.run(main())
