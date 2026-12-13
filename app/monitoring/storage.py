import json
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ValidationError
from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.config import settings


class MonitoringStatus(BaseModel):
    status: Literal["online", "offline"]
    checked_at: datetime
    status_code: int | None = None


def status_key(site_id: int) -> str:
    return f"site:{site_id}:status"


async def get_status(
    redis: Redis,
    site_id: int,
) -> MonitoringStatus | None:
    try:
        value = await redis.get(
            status_key(site_id)
        )

        if value is None:
            return None

        return MonitoringStatus.model_validate_json(
            value
        )

    except (RedisError, ValidationError):
        return None


async def save_status(
    redis: Redis,
    site_id: int,
    status: MonitoringStatus,
) -> None:
    await redis.set(
        status_key(site_id),
        status.model_dump_json(),
        ex=settings.STATUS_TTL,
    )