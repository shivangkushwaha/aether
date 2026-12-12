import logging

from app.db.database import AsyncSessionLocal
from app.rag.document_loader import load_knowledge_documents
from app.rag.chunking_service import chunk_text
from app.rag.embedding_service import generate_embeddings
from app.rag.knowledge_repository import (
    save_knowledge_chunks,
    delete_chunks_by_source,
)

logger = logging.getLogger(__name__)


async def ingest_knowledge_base() -> dict:
    documents = load_knowledge_documents()

    if not documents:
        return {
            "documents_processed": 0,
            "chunks_stored": 0,
        }

    prepared_chunks = []

    for document in documents:
        chunks = chunk_text(document["content"])

        for index, chunk in enumerate(chunks):
            prepared_chunks.append({
                "source": document["source"],
                "title": document["title"],
                "chunk_index": index,
                "content": chunk,
            })

    embeddings = generate_embeddings([
        chunk["content"] for chunk in prepared_chunks
    ])

    for chunk, embedding in zip(
        prepared_chunks,
        embeddings,
        strict=True,
    ):
        chunk["embedding"] = embedding

    async with AsyncSessionLocal() as db:
        try:
            # Replace existing chunks for these sources.
            for source in {doc["source"] for doc in documents}:
                await delete_chunks_by_source(db, source)

            stored_count = await save_knowledge_chunks(
                db,
                prepared_chunks,
            )

        except Exception:
            await db.rollback()
            logger.exception("Knowledge ingestion failed")
            raise

    logger.info(
        "Knowledge ingestion completed | documents=%s | chunks=%s",
        len(documents),
        stored_count,
    )

    return {
        "documents_processed": len(documents),
        "chunks_stored": stored_count,
    }