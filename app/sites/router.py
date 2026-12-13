from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    Header,
    HTTPException,
)
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis import get_redis
from app.normalization import InvalidURLError
from app.sites import service
from app.sites.schemas import (
    SiteCreate,
    SiteResponse,
)


router = APIRouter(
    prefix="/api/sites",
    tags=["Sites"],
)

UserID = Annotated[
    UUID,
    Header(alias="X-User-ID"),
]

Database = Annotated[
    AsyncSession,
    Depends(get_db),
]

RedisConnection = Annotated[
    Redis,
    Depends(get_redis),
]


@router.post(
    "",
    response_model=SiteResponse,
)
async def create_site(
    data: SiteCreate,
    user_id: UserID,
    db: Database,
    redis: RedisConnection,
):
    try:
        return await service.add_site(
            db,
            redis,
            user_id,
            data.url,
        )

    except InvalidURLError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc


@router.get(
    "",
    response_model=list[SiteResponse],
)
async def get_sites(
    user_id: UserID,
    db: Database,
    redis: RedisConnection,
):
    return await service.list_sites(
        db,
        redis,
        user_id,
    )