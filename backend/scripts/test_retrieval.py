import asyncio

from app.db.database import AsyncSessionLocal
from app.rag.retrieval_service import search_knowledge


async def main():
    query =     "My shipment is delayed. What should I do?"


    print("\nAETHER Semantic Search")
    print("=" * 60)
    print("Customer question:", query)

    async with AsyncSessionLocal() as db:
        results = await search_knowledge(
            db=db,
            query=query,
            top_k=5,
        )

    if not results:
        print("\nNo relevant knowledge chunks found.")
        return

    for index, item in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("-" * 60)
        print("Source:", item["source"])
        print("Title:", item["title"])
        print("Chunk:", item["chunk_index"])
        print("Similarity:", item["similarity"])
        print("Content:", item["content"])


if __name__ == "__main__":
    asyncio.run(main())