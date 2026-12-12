
import asyncio
from sqlalchemy import select, func

from app.db.database import AsyncSessionLocal
from app.db.models import KnowledgeChunk


async def main():
    async with AsyncSessionLocal() as db:
        statement = (
            select(
                KnowledgeChunk.source,
                func.count(KnowledgeChunk.id).label("chunk_count"),
            )
            .group_by(KnowledgeChunk.source)
            .order_by(KnowledgeChunk.source)
        )

        result = await db.execute(statement)

        print("\nKNOWLEDGE BASE VERIFICATION")
        print("=" * 60)

        total = 0

        for source, count in result.all():
            print(f"{source}: {count} chunks")
            total += count

        print("-" * 60)
        print(f"Total chunks: {total}")

        assert total > 0

        print("Database verification passed.")


if __name__ == "__main__":
    asyncio.run(main())
