from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-small-en-v1.5"


def main():
    print("Loading AETHER embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    texts = [
        "How can I return my order?",
        "What is the refund policy?",
    ]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
    )

    print("Embedding model loaded successfully.")
    print("Number of embeddings:", len(embeddings))
    print("Embedding dimensions:", embeddings.shape[1])


if __name__ == "__main__":
    main()