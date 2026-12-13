import pytest

from app.normalization import (
    InvalidURLError,
    normalize_url,
)


@pytest.mark.parametrize(
    "raw_url, expected",
    [
        ("Example.com", "https://example.com"),
        ("example.com", "https://example.com"),
        ("https://example.com/", "https://example.com"),
        ("example.com:443", "https://example.com"),
        ("  example.com  ", "https://example.com"),
        ("HTTPS://EXAMPLE.COM", "https://example.com"),
        ("https://example.com#test", "https://example.com"),
        ("https://example.com/#test", "https://example.com"),
        ("http://example.com:80/", "http://example.com"),
        ("https://example.com:443/", "https://example.com"),
        ("example.com:8080", "https://example.com:8080"),
        ("http://example.com", "http://example.com"),
        ("https://example.com.", "https://example.com"),
        (
            "https://пример.рф",
            "https://xn--e1afmkfd.xn--p1ai",
        ),
        (
            "https://example.com/Api",
            "https://example.com/Api",
        ),
        (
            "https://example.com/api/",
            "https://example.com/api/",
        ),
        (
            "https://example.com?name=test",
            "https://example.com?name=test",
        ),
        (
            "https://8.8.8.8/",
            "https://8.8.8.8",
        ),
    ],
)
def test_normalize_valid_url(raw_url, expected):
    assert normalize_url(raw_url) == expected


@pytest.mark.parametrize(
    "raw_url",
    [
        "",
        "   ",
        "localhost",
        "http://localhost",
        "localhost:8000",
        "test.localhost",
        "127.0.0.1",
        "192.168.1.1",
        "10.0.0.1",
        "172.16.0.1",
        "169.254.169.254",
        "0.0.0.0",
        "224.0.0.1",
        "http://[::1]",
        "http://[fc00::1]",
        "http://[fe80::1]",
        "ftp://example.com",
        "file:///etc/passwd",
        "javascript:alert(1)",
        "not a website",
        "https://",
        "example.com:99999",
        "example.com:0",
        "example.com:",
        "https://user:password@example.com",
        "http://2130706433",
        "http://127.1",
        "http://0x7f000001",
        "http://example..com",
        "http://-example.com",
        "http://server.internal",
        "https://exa mple.com",
    ],
)
def test_reject_invalid_url(raw_url):
    with pytest.raises(InvalidURLError):
        normalize_url(raw_url)


def test_equivalent_urls():
    urls = [
        "Example.com",
        "https://example.com/",
        "example.com:443",
        "HTTPS://EXAMPLE.COM",
    ]

    normalized = {
        normalize_url(url)
        for url in urls
    }

    assert normalized == {"https://example.com"}


def test_normalization_is_idempotent():
    url = "HTTPS://Example.COM:443/#test"

    normalized = normalize_url(url)

    assert normalize_url(normalized) == normalized