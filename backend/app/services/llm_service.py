
import logging

from langchain_openai import ChatOpenAI

from app.core.config import settings

logger = logging.getLogger(__name__)


def get_llm() -> ChatOpenAI:
    if settings.LLM_PROVIDER.lower() != "openai":
        raise ValueError("Unsupported LLM provider")

    if not settings.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is not configured")

    if not settings.LLM_MODEL:
        raise ValueError("LLM_MODEL is not configured")

    logger.info(
        "Initializing LLM: provider=%s model=%s",
        settings.LLM_PROVIDER,
        settings.LLM_MODEL,
    )

    return ChatOpenAI(
        model=settings.LLM_MODEL,
        api_key=settings.OPENAI_API_KEY,
        temperature=1.0,
        timeout=30,
        max_retries=2,
    )
