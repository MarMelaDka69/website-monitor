import asyncio
import socket
from unittest.mock import AsyncMock

import pytest

from app.monitoring.security import (
    SafeResolver,
    UnsafeAddressError,
    validate_public_ip,
)


@pytest.mark.parametrize(
    "address",
    [
        "127.0.0.1",
        "192.168.1.1",
        "10.0.0.1",
        "172.16.0.1",
        "169.254.169.254",
        "0.0.0.0",
        "224.0.0.1",
        "::1",
        "fc00::1",
        "fe80::1",
        "::ffff:127.0.0.1",
    ],
)
def test_block_private_ip(address):
    with pytest.raises(UnsafeAddressError):
        validate_public_ip(address)


@pytest.mark.parametrize(
    "address",
    [
        "8.8.8.8",
        "1.1.1.1",
        "2606:4700:4700::1111",
    ],
)
def test_allow_public_ip(address):
    assert validate_public_ip(address) == address


@pytest.mark.asyncio
async def test_resolver_blocks_private_dns(monkeypatch):
    loop = asyncio.get_running_loop()

    lookup = AsyncMock(
        return_value=[
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                socket.IPPROTO_TCP,
                "",
                ("192.168.1.1", 443),
            )
        ]
    )

    monkeypatch.setattr(
        loop,
        "getaddrinfo",
        lookup,
    )

    resolver = SafeResolver()

    with pytest.raises(UnsafeAddressError):
        await resolver.resolve(
            "example.com",
            443,
        )


@pytest.mark.asyncio
async def test_resolver_returns_public_ip(monkeypatch):
    loop = asyncio.get_running_loop()

    lookup = AsyncMock(
        return_value=[
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                socket.IPPROTO_TCP,
                "",
                ("8.8.8.8", 443),
            )
        ]
    )

    monkeypatch.setattr(
        loop,
        "getaddrinfo",
        lookup,
    )

    resolver = SafeResolver()

    results = await resolver.resolve(
        "example.com",
        443,
    )

    assert len(results) == 1
    assert results[0]["host"] == "8.8.8.8"
    assert results[0]["port"] == 443
    assert results[0]["hostname"] == "example.com"


@pytest.mark.asyncio
async def test_resolver_blocks_mixed_addresses(monkeypatch):
    loop = asyncio.get_running_loop()

    lookup = AsyncMock(
        return_value=[
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                socket.IPPROTO_TCP,
                "",
                ("8.8.8.8", 443),
            ),
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                socket.IPPROTO_TCP,
                "",
                ("127.0.0.1", 443),
            ),
        ]
    )

    monkeypatch.setattr(
        loop,
        "getaddrinfo",
        lookup,
    )

    resolver = SafeResolver()

    with pytest.raises(UnsafeAddressError):
        await resolver.resolve(
            "example.com",
            443,
        )


@pytest.mark.asyncio
async def test_resolver_empty_result(monkeypatch):
    loop = asyncio.get_running_loop()

    monkeypatch.setattr(
        loop,
        "getaddrinfo",
        AsyncMock(return_value=[]),
    )

    resolver = SafeResolver()

    with pytest.raises(UnsafeAddressError):
        await resolver.resolve(
            "example.com",
            443,
        )