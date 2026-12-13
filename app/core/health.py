import asyncio
import logging

from sqlalchemy import text

from app.core.database import engine
from app.core.redis import redis_client


logger = logging.getLogger(__name__)


async def check_postgres() -> bool:
    try:
        async with asyncio.timeout(3):
            async with engine.connect() as connection:
                await connection.execute(text("SELECT 1"))

        return True

    except Exception as exc:
        logger.warning(
            "PostgreSQL healthcheck failed: %s",
            type(exc).__name__,
        )

        return False


async def check_redis() -> bool:
    try:
        async with asyncio.timeout(3):
            return bool(await redis_client.ping())

    except Exception as exc:
        logger.warning(
            "Redis healthcheck failed: %s",
            type(exc).__name__,
        )

        return False


async def check_dependencies() -> dict:
    postgres, redis = await asyncio.gather(
        check_postgres(),
        check_redis(),
    )

    return {
        "status": "ok" if postgres and redis else "degraded",
        "postgres": "ok" if postgres else "unavailable",
        "redis": "ok" if redis else "unavailable",
    }