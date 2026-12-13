from uuid import UUID
from sqlalchemy import delete

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.sites.models import Site, UserSite


async def get_or_create_site(
    db: AsyncSession,
    url: str,
) -> Site:
    statement = (
        insert(Site)
        .values(url=url)
        .on_conflict_do_nothing(
            index_elements=["url"]
        )
    )

    await db.execute(statement)

    result = await db.execute(
        select(Site).where(Site.url == url)
    )

    return result.scalar_one()


async def subscribe_user(
    db: AsyncSession,
    user_id: UUID,
    site_id: int,
) -> None:
    statement = (
        insert(UserSite)
        .values(
            user_id=user_id,
            site_id=site_id,
        )
        .on_conflict_do_nothing(
            index_elements=[
                "user_id",
                "site_id",
            ]
        )
    )

    await db.execute(statement)


async def get_user_sites(
    db: AsyncSession,
    user_id: UUID,
) -> list[Site]:
    statement = (
        select(Site)
        .join(
            UserSite,
            UserSite.site_id == Site.id,
        )
        .where(UserSite.user_id == user_id)
        .order_by(Site.id)
    )

    result = await db.execute(statement)

    return list(result.scalars().all())


async def get_all_sites(
    db: AsyncSession,
) -> list[Site]:

    active_subscription = (
        select(UserSite.site_id)
        .where(UserSite.site_id == Site.id)
        .exists()
    )

    statement = (
        select(Site)
        .where(active_subscription)
        .order_by(Site.id)
    )

    result = await db.execute(statement)

    return list(result.scalars().all())


async def unsubscribe_user(
    db: AsyncSession,
    user_id: UUID,
    site_id: int,
) -> bool:

    statement = (
        delete(UserSite)
        .where(
            UserSite.user_id == user_id,
            UserSite.site_id == site_id,
        )
        .returning(UserSite.site_id)
    )

    result = await db.execute(statement)

    return result.scalar_one_or_none() is not None