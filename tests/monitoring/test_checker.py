import asyncio
from unittest.mock import AsyncMock, MagicMock

import aiohttp
import pytest

from app.monitoring.checker import check_site


def make_session(status_code):
    session = MagicMock()

    response = MagicMock()
    response.status = status_code

    context = MagicMock()

    context.__aenter__ = AsyncMock(
        return_value=response
    )

    context.__aexit__ = AsyncMock(
        return_value=False
    )

    session.get.return_value = context

    return session


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status_code, expected",
    [
        (200, "online"),
        (204, "online"),
        (301, "online"),
        (302, "online"),
        (403, "offline"),
        (404, "offline"),
        (500, "offline"),
        (503, "offline"),
    ],
)
async def test_http_status(status_code, expected):
    session = make_session(status_code)

    result = await check_site(
        session,
        "https://example.com",
    )

    assert result.status == expected
    assert result.status_code == status_code
    assert result.checked_at is not None

    session.get.assert_called_once_with(
        "https://example.com",
        allow_redirects=False,
    )


@pytest.mark.asyncio
async def test_timeout():
    session = MagicMock()

    session.get.side_effect = asyncio.TimeoutError()

    result = await check_site(
        session,
        "https://example.com",
    )

    assert result.status == "offline"
    assert result.status_code is None


@pytest.mark.asyncio
async def test_connection_error():
    session = MagicMock()

    session.get.side_effect = (
        aiohttp.ClientConnectionError()
    )

    result = await check_site(
        session,
        "https://example.com",
    )

    assert result.status == "offline"
    assert result.status_code is None


@pytest.mark.asyncio
async def test_private_address():
    session = MagicMock()

    result = await check_site(
        session,
        "http://127.0.0.1",
    )

    assert result.status == "offline"

    session.get.assert_not_called()