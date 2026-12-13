import asyncio
import logging
import socket

import aiohttp

from app.core.config import settings
from app.core.database import (
    async_session,
    engine,
)
from app.core.redis import redis_client

from app.monitoring.checker import check_site
from app.monitoring.security import SafeResolver
from app.monitoring.storage import save_status

from app.sites.repository import get_all_sites


logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger(__name__)


async def check_and_save(
    session,
    redis,
    semaphore,
    site_id,
    url,
):
    async with semaphore:

        try:
            result = await check_site(
                session,
                url,
            )

            await save_status(
                redis,
                site_id,
                result,
            )

            logger.info(
                "Checked %s: %s (HTTP %s)",
                url,
                result.status,
                result.status_code,
            )

        except Exception:
            logger.exception(
                "Failed to process site %s",
                site_id,
            )


async def run_cycle(session, redis):
    async with async_session() as db:
        sites = await get_all_sites(db)

    semaphore = asyncio.Semaphore(
        settings.MAX_CONCURRENT_CHECKS
    )

    logger.info(
        "Starting monitoring cycle: %s sites",
        len(sites),
    )

    tasks = [
        check_and_save(
            session,
            redis,
            semaphore,
            site.id,
            site.url,
        )
        for site in sites
    ]

    await asyncio.gather(*tasks)

    logger.info("Monitoring cycle completed")


async def run_worker():
    logger.info("Monitoring worker started")

    timeout = aiohttp.ClientTimeout(
        total=settings.REQUEST_TIMEOUT,
    )

    resolver = SafeResolver()

    connector = aiohttp.TCPConnector(
        resolver=resolver,
        use_dns_cache=False,
        family=socket.AF_UNSPEC,
        limit=settings.MAX_CONCURRENT_CHECKS,
        force_close=True,
    )

    try:
        async with aiohttp.ClientSession(
            timeout=timeout,
            connector=connector,
            headers={
                "User-Agent": settings.USER_AGENT,
            },
            trust_env=False,
            cookie_jar=aiohttp.DummyCookieJar(),
            auto_decompress=False,
        ) as session:

            while True:
                started = asyncio.get_running_loop().time()

                try:
                    await run_cycle(
                        session,
                        redis_client,
                    )

                except Exception:
                    logger.exception(
                        "Monitoring cycle failed"
                    )

                elapsed = (
                    asyncio.get_running_loop().time()
                    - started
                )

                delay = max(
                    0,
                    settings.CHECK_INTERVAL - elapsed,
                )

                await asyncio.sleep(delay)

    finally:
        await resolver.close()
        await redis_client.aclose()
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(run_worker())