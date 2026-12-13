import asyncio
import ipaddress
import logging

from datetime import datetime, timezone
from urllib.parse import urlsplit

import aiohttp

from app.monitoring.storage import MonitoringStatus

from app.normalization import (
    InvalidURLError,
    normalize_url,
)

from app.monitoring.security import (
    UnsafeAddressError,
    validate_public_ip,
)


logger = logging.getLogger(__name__)


async def check_site(
    session: aiohttp.ClientSession,
    url: str,
) -> MonitoringStatus:

    status = "offline"
    status_code = None

    try:
        url = normalize_url(url)
        host = urlsplit(url).hostname

        try:
            ip = ipaddress.ip_address(host)

        except ValueError:
            pass

        else:
            validate_public_ip(str(ip))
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
            "Website check failed (%s)",
            type(exc).__name__,
        )

    return MonitoringStatus(
        status=status,
        status_code=status_code,
        checked_at=datetime.now(timezone.utc),
    )