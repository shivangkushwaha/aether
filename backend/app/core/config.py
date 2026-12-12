from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Resolve backend/.env independently of the terminal's working directory
BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_DIR / ".env"


class Settings(BaseSettings):
    # Application
    APP_NAME: str
    APP_ENV: str
    DEBUG: bool

    # Database
    DATABASE_URL: str

    # Redis
    REDIS_URL: str

    # LLM
    LLM_PROVIDER: str
    OPENAI_API_KEY: str = ""
    LLM_MODEL: str = ""

    # Embeddings
    EMBEDDING_MODEL: str
    EMBEDDING_DIMENSION: int

    # RAG
    RAG_TOP_K: int
    CHUNK_SIZE: int
    CHUNK_OVERLAP: int

    # Agent safety
    AUTO_REFUND_ENABLED: bool
    AUTO_REFUND_LIMIT: float

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )
    
    RAG_MIN_SIMILARITY: float = 0.50
    
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30


settings = Settings()
