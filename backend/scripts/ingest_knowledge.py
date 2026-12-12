import asyncio
from app.rag.ingestion_service import ingest_knowledge_base


async def main():
    print("\nStarting AETHER knowledge ingestion...\n")

    result = await ingest_knowledge_base()

    print("\nIngestion completed!")
    print("Documents processed:", result["documents_processed"])
    print("Chunks stored:", result["chunks_stored"])


if __name__ == "__main__":
    asyncio.run(main())