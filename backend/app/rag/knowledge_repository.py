
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import KnowledgeChunk


async def save_knowledge_chunks(
    db: AsyncSession,
    chunks: list[dict],
) -> int:
    if not chunks:
        return 0

    records = [
        KnowledgeChunk(
            source=chunk["source"],
            title=chunk["title"],
            chunk_index=chunk["chunk_index"],
            content=chunk["content"],
            embedding=chunk["embedding"],
            extra_data=chunk.get("extra_data"),
        )
        for chunk in chunks
    ]

    db.add_all(records)

    # Commit is managed by the ingestion service.
    return len(records)


async def get_all_knowledge_chunks(
    db: AsyncSession,
) -> list[KnowledgeChunk]:
    result = await db.execute(
        select(KnowledgeChunk).order_by(
            KnowledgeChunk.source,
            KnowledgeChunk.chunk_index,
        )
    )

    return list(result.scalars().all())


async def delete_chunks_by_source(
    db: AsyncSession,
    source: str,
) -> int:
    result = await db.execute(
        delete(KnowledgeChunk).where(
            KnowledgeChunk.source == source
        )
    )

    # Commit is managed by the ingestion service.
    return result.rowcount or 0
