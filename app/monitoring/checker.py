import asyncio
import logging
from datetime import datetime, timezone

import aiohttp

from app.monitoring.storage import MonitoringStatus
from app.normalization import (
    InvalidURLError,
    normalize_url,
)
from app.monitoring.security import UnsafeAddressError


logger = logging.getLogger(__name__)


async def check_site(
    session: aiohttp.ClientSession,
    url: str,
) -> MonitoringStatus:

    status = "offline"
    status_code = None

    try:
        url = normalize_url(url)

        async with session.get(
            url,
            allow_redirects=False,
        ) as response:

            status_code = response.status

            if 200 <= status_code < 400:
                status = "online"

    except (
        aiohttp.ClientError,
        asyncio.TimeoutError,
        InvalidURLError,
        UnsafeAddressError,
    ) as exc:

        logger.warning(
            "Website check failed: %s (%s)",
            url,
            type(exc).__name__,
        )

    return MonitoringStatus(
        status=status,
        status_code=status_code,
        checked_at=datetime.now(timezone.utc),
    )