from fastapi import APIRouter
from sqlalchemy import text
from redis.asyncio import Redis

from app.db.database import engine
from app.core.config import settings

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/database")
async def database_health():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT 1"))
            print(result)

        return {
            "database": "connected",
            "result": result.scalar()
        }

    except Exception as e:
        return {
            "database": "disconnected"
        }


@router.get("/redis")
async def redis_health():
    redis = Redis.from_url(settings.REDIS_URL)

    try:
        response = await redis.ping()

        return {
            "redis": "connected",
            "ping": response
        }

    except Exception:
        return {
            "redis": "disconnected"
        }

    finally:
        await redis.aclose()