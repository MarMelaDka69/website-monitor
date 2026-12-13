import ipaddress
import re
from urllib.parse import urlsplit, urlunsplit

from app.normalization.exceptions import InvalidURLError


ALLOWED_SCHEMES = {"http", "https"}

DEFAULT_PORTS = {
    "http": 80,
    "https": 443,
}

DOMAIN_LABEL = re.compile(
    r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$"
)


def validate_host(host: str) -> str:
    host = host.lower().rstrip(".")

    if "%" in host:
        raise InvalidURLError("Invalid hostname")

    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None

    if ip is not None:
        if not ip.is_global or ip.is_multicast:
            raise InvalidURLError(
                "Non-public IP addresses are not allowed"
            )

        return ip.compressed

    try:
        host = host.encode("idna").decode("ascii").lower()
    except UnicodeError as exc:
        raise InvalidURLError("Invalid domain name") from exc

    if (
        host == "localhost"
        or host.endswith(
            (".localhost", ".local", ".internal", ".localdomain")
        )
    ):
        raise InvalidURLError(
            "Local addresses are not allowed"
        )

    labels = host.split(".")

    if len(labels) < 2 or len(host) > 253:
        raise InvalidURLError("Invalid domain name")

    if not all(
        DOMAIN_LABEL.fullmatch(label)
        for label in labels
    ):
        raise InvalidURLError("Invalid domain name")

    if labels[-1].isdigit() or labels[-1].startswith("0x"):
        raise InvalidURLError("Invalid hostname")

    return host


def normalize_url(value: str) -> str:
    if not isinstance(value, str):
        raise InvalidURLError("URL must be a string")

    value = value.strip()

    if not value:
        raise InvalidURLError("URL cannot be empty")

    if any(
        char.isspace()
        or ord(char) < 32
        or ord(char) == 127
        for char in value
    ):
        raise InvalidURLError(
            "URL contains invalid characters"
        )

    if "\\" in value:
        raise InvalidURLError("Invalid URL")

    if "://" not in value:
        value = f"https://{value}"

    try:
        parsed = urlsplit(value)

        scheme = parsed.scheme.lower()
        host = parsed.hostname
        port = parsed.port

    except ValueError as exc:
        raise InvalidURLError("Invalid URL") from exc

    if scheme not in ALLOWED_SCHEMES:
        raise InvalidURLError(
            "Only HTTP and HTTPS are allowed"
        )

    if not host:
        raise InvalidURLError("Hostname is required")

    if (
        parsed.username is not None
        or parsed.password is not None
    ):
        raise InvalidURLError(
            "Credentials in URLs are not allowed"
        )

    if parsed.netloc.endswith(":") or port == 0:
        raise InvalidURLError("Invalid port")

    host = validate_host(host)

    netloc = f"[{host}]" if ":" in host else host

    if port is not None and port != DEFAULT_PORTS[scheme]:
        netloc = f"{netloc}:{port}"

    path = parsed.path

    if path == "/":
        path = ""

    return urlunsplit(
        (
            scheme,
            netloc,
            path,
            parsed.query,
            "",
        )
    )