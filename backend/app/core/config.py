
# from pydantic_settings import BaseSettings, SettingsConfigDict


# class Settings(BaseSettings):
#     APP_NAME: str = "AETHER"
#     APP_ENV: str = "development"
#     DEBUG: bool = True

#     DATABASE_URL: str = (
#         "postgresql+asyncpg://postgres:postgres@localhost:5432/aether_dev"
#     )

#     REDIS_URL: str = "redis://localhost:6379/0"

#     LLM_PROVIDER: str = "openai"
#     OPENAI_API_KEY: str = ""
#     LLM_MODEL: str = ""

#     EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"
#     EMBEDDING_DIMENSION: int = 384

#     RAG_TOP_K: int = 5
#     CHUNK_SIZE: int = 700
#     CHUNK_OVERLAP: int = 100

#     AUTO_REFUND_ENABLED: bool = False
#     AUTO_REFUND_LIMIT: float = 500

#     model_config = SettingsConfigDict(
#         env_file=".env",
#         env_file_encoding="utf-8",
#         extra="ignore"
#     )


# settings = Settings()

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
