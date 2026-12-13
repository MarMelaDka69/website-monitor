import asyncio
import ipaddress
import socket

from aiohttp.abc import AbstractResolver


class UnsafeAddressError(OSError):
    """Raised when an address is unsafe for monitoring."""


def validate_public_ip(address: str) -> str:
    try:
        ip = ipaddress.ip_address(address)
    except ValueError as exc:
        raise UnsafeAddressError(
            "Invalid IP address"
        ) from exc

    if isinstance(ip, ipaddress.IPv6Address):
        if ip.ipv4_mapped is not None:
            ip = ip.ipv4_mapped

    if (
        not ip.is_global
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_unspecified
    ):
        raise UnsafeAddressError(
            "Non-public IP addresses are prohibited"
        )

    return ip.compressed


class SafeResolver(AbstractResolver):

    async def resolve(
        self,
        host: str,
        port: int = 0,
        family: int = socket.AF_UNSPEC,
    ):
        loop = asyncio.get_running_loop()

        addresses = await loop.getaddrinfo(
            host,
            port,
            family=family,
            type=socket.SOCK_STREAM,
        )

        results = []

        for af, socktype, proto, _, sockaddr in addresses:
            address = sockaddr[0]

            validate_public_ip(address)

            results.append({
                "hostname": host,
                "host": address,
                "port": port,
                "family": af,
                "proto": proto,
                "flags": socket.AI_NUMERICHOST,
            })

        if not results:
            raise UnsafeAddressError(
                "No public addresses found"
            )

        return results

    async def close(self):
        pass