from app.rag.document_loader import load_knowledge_documents
from app.rag.chunking_service import chunk_text
from app.rag.embedding_service import generate_embeddings


def main():
    print("\n=== AETHER RAG PREPROCESSING TEST ===")

    documents = load_knowledge_documents()

    print(f"Documents loaded: {len(documents)}")

    if not documents:
        raise RuntimeError("No knowledge documents found")

    all_chunks = []

    for document in documents:
        chunks = chunk_text(document["content"])

        print(
            f"{document['source']}: "
            f"{len(chunks)} chunks"
        )

        for index, chunk in enumerate(chunks):
            all_chunks.append(
                {
                    "source": document["source"],
                    "title": document["title"],
                    "chunk_index": index,
                    "content": chunk,
                }
            )

    print(f"\nTotal chunks: {len(all_chunks)}")

    embeddings = generate_embeddings(
        [chunk["content"] for chunk in all_chunks]
    )

    print(f"Total embeddings: {len(embeddings)}")
    print(f"Embedding dimensions: {len(embeddings[0])}")

    print("\nAETHER RAG preprocessing successful!")


if __name__ == "__main__":
    main()