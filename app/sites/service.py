from uuid import UUID

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.monitoring.storage import get_status
from app.normalization import normalize_url
from app.sites import repository
from app.sites.models import Site
from app.sites.schemas import SiteResponse


async def build_site_response(
    redis: Redis,
    site: Site,
) -> SiteResponse:
    cached = await get_status(
        redis,
        site.id,
    )

    return SiteResponse(
        id=site.id,
        url=site.url,
        created_at=site.created_at,
        status=(
            cached.status
            if cached
            else "unknown"
        ),
        last_checked=(
            cached.checked_at
            if cached
            else None
        ),
        status_code=(
            cached.status_code
            if cached
            else None
        ),
    )


async def add_site(
    db: AsyncSession,
    redis: Redis,
    user_id: UUID,
    raw_url: str,
) -> SiteResponse:
    normalized_url = normalize_url(raw_url)

    async with db.begin():
        site = await repository.get_or_create_site(
            db,
            normalized_url,
        )

        await repository.subscribe_user(
            db,
            user_id,
            site.id,
        )

    return await build_site_response(
        redis,
        site,
    )


async def list_sites(
    db: AsyncSession,
    redis: Redis,
    user_id: UUID,
) -> list[SiteResponse]:
    sites = await repository.get_user_sites(
        db,
        user_id,
    )

    return [
        await build_site_response(redis, site)
        for site in sites
    ]


async def remove_site(
    db: AsyncSession,
    user_id: UUID,
    site_id: int,
) -> bool:

    async with db.begin():
        removed = await repository.unsubscribe_user(
            db,
            user_id,
            site_id,
        )

    return removed