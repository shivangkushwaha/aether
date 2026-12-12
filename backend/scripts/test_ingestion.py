
import asyncio

from app.rag.ingestion_service import ingest_knowledge_base


async def main():
    result = await ingest_knowledge_base()

    print("\nINGESTION RESULT")
    print("=" * 50)
    print(result)

    assert result["documents_processed"] > 0
    assert result["chunks_stored"] > 0

    print("\nKnowledge ingestion validation passed.")


if __name__ == "__main__":
    asyncio.run(main())
