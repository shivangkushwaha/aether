import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import KnowledgeChunk
from app.rag.embedding_service import generate_query_embedding

logger = logging.getLogger(__name__)


# async def search_knowledge(
#     db: AsyncSession,
#     query: str,
#     top_k: int | None = None,
# # ) -> list[dict]:

#     if not query or not query.strip():
#         return []

#     top_k = top_k or settings.RAG_TOP_K

#     if top_k <= 0:
#         raise ValueError("top_k must be greater than zero")

#     query_embedding = generate_query_embedding(query.strip())

#     distance = KnowledgeChunk.embedding.cosine_distance(
#         query_embedding
#     ).label("distance")

#     statement = (
#         select(KnowledgeChunk, distance)
#         .where(KnowledgeChunk.embedding.is_not(None))
#         .order_by(distance)
#         .limit(top_k)
#     )

#     result = await db.execute(statement)

#     matches = []

#     for chunk, cosine_distance in result.all():
#         similarity = 1 - float(cosine_distance)

#         matches.append({
#             "source": chunk.source,
#             "title": chunk.title,
#             "chunk_index": chunk.chunk_index,
#             "content": chunk.content,
#             "similarity": round(similarity, 4),
#         })

#     logger.info(
#         "Knowledge search completed | query_length=%s | results=%s",
#         len(query),
#         len(matches),
#     )

#     return matches


async def search_knowledge(db, query, top_k=None):
    if not query or not query.strip():
        return []

    top_k = top_k or settings.RAG_TOP_K

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    query_embedding = generate_query_embedding(query.strip())

    distance = KnowledgeChunk.embedding.cosine_distance(
        query_embedding
    ).label("distance")

    statement = (
        select(KnowledgeChunk, distance)
        .where(KnowledgeChunk.embedding.is_not(None))
        .order_by(distance)
        .limit(top_k)
    )

    result = await db.execute(statement)

    matches = []

    for chunk, cosine_distance in result.all():
        similarity = 1 - float(cosine_distance)

        if similarity < settings.RAG_MIN_SIMILARITY:
            continue

        matches.append({
            "source": chunk.source,
            "title": chunk.title,
            "chunk_index": chunk.chunk_index,
            "content": chunk.content,
            "similarity": round(similarity, 4),
        })

    logger.info(
        "Knowledge search completed | query_length=%s | "
        "results=%s | threshold=%.2f",
        len(query),
        len(matches),
        settings.RAG_MIN_SIMILARITY,
    )

    return matches
