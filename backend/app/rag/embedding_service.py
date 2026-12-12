import logging
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.core.config import settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    logger.info(
        "Loading embedding model: %s",
        settings.EMBEDDING_MODEL,
    )

    return SentenceTransformer(settings.EMBEDDING_MODEL)


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    )

    if embeddings.shape[1] != settings.EMBEDDING_DIMENSION:
        raise ValueError(
            f"Expected {settings.EMBEDDING_DIMENSION} dimensions, "
            f"got {embeddings.shape[1]}"
        )

    return embeddings.tolist()


def generate_query_embedding(text: str) -> list[float]:
    query = (
        "Represent this sentence for searching relevant passages: "
        + text
    )

    return generate_embeddings([query])[0]