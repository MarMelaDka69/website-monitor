import json
import os
from datetime import datetime, timezone
from uuid import uuid4

import aiohttp
import httpx
import pytest

from fastapi.testclient import TestClient
from redis import Redis

from app.core.config import settings
from app.main import app


pytestmark = pytest.mark.skipif(
    os.getenv("RUN_INTEGRATION_TESTS") != "1",
    reason="Integration tests require PostgreSQL and Redis",
)


@pytest.fixture
def client():
    assert settings.POSTGRES_DB == "website_monitor_test"
    assert settings.REDIS_DB == 1

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def headers():
    return {
        "X-User-ID": str(uuid4())
    }


@pytest.fixture
def domain():
    return f"{uuid4().hex}.example.com"


def test_add_site(client, headers, domain):
    response = client.post(
        "/api/sites",
        headers=headers,
        json={"url": domain},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["url"] == f"https://{domain}"
    assert data["status"] == "unknown"


def test_duplicate_site(client, headers, domain):
    urls = [
        domain,
        f"https://{domain}/",
        f"{domain}:443",
    ]

    ids = []

    for url in urls:
        response = client.post(
            "/api/sites",
            headers=headers,
            json={"url": url},
        )

        assert response.status_code == 200

        ids.append(
            response.json()["id"]
        )

    assert len(set(ids)) == 1

    response = client.get(
        "/api/sites",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_invalid_url(client, headers):
    response = client.post(
        "/api/sites",
        headers=headers,
        json={"url": "127.0.0.1"},
    )

    assert response.status_code == 422


def test_shared_site(client, headers, domain):
    second_user = {
        "X-User-ID": str(uuid4())
    }

    first = client.post(
        "/api/sites",
        headers=headers,
        json={"url": domain},
    )

    second = client.post(
        "/api/sites",
        headers=second_user,
        json={"url": domain},
    )

    assert first.status_code == 200
    assert second.status_code == 200

    assert (
        first.json()["id"]
        == second.json()["id"]
    )


def test_user_isolation(client, headers, domain):
    response = client.post(
        "/api/sites",
        headers=headers,
        json={"url": domain},
    )

    assert response.status_code == 200

    other_user = {
        "X-User-ID": str(uuid4())
    }

    response = client.get(
        "/api/sites",
        headers=other_user,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_status_from_redis(
    client,
    headers,
    domain,
):
    response = client.post(
        "/api/sites",
        headers=headers,
        json={"url": domain},
    )

    assert response.status_code == 200

    site_id = response.json()["id"]

    redis = Redis.from_url(
        settings.redis_url,
        decode_responses=True,
    )

    key = f"site:{site_id}:status"

    try:
        redis.set(
            key,
            json.dumps({
                "status": "online",
                "status_code": 200,
                "checked_at": datetime.now(
                    timezone.utc
                ).isoformat(),
            }),
            ex=180,
        )

        response = client.get(
            "/api/sites",
            headers=headers,
        )

        assert response.status_code == 200

        site = response.json()[0]

        assert site["status"] == "online"
        assert site["status_code"] == 200
        assert site["last_checked"] is not None

        assert 0 < redis.ttl(key) <= 180

        redis.delete(key)

        response = client.get(
            "/api/sites",
            headers=headers,
        )

        assert response.status_code == 200

        site = response.json()[0]

        assert site["status"] == "unknown"
        assert site["last_checked"] is None
        assert site["status_code"] is None

    finally:
        redis.delete(key)
        redis.close()


def test_api_does_not_check_external_sites(
    client,
    headers,
    domain,
    monkeypatch,
):
    async def forbidden_request(*args, **kwargs):
        pytest.fail(
            "API must not contact external websites"
        )

    monkeypatch.setattr(
        httpx.AsyncClient,
        "request",
        forbidden_request,
    )

    monkeypatch.setattr(
        httpx.AsyncClient,
        "send",
        forbidden_request,
    )

    monkeypatch.setattr(
        aiohttp.ClientSession,
        "_request",
        forbidden_request,
    )

    response = client.post(
        "/api/sites",
        headers=headers,
        json={"url": domain},
    )

    assert response.status_code == 200

    response = client.get(
        "/api/sites",
        headers=headers,
    )

    assert response.status_code == 200



def test_delete_site(client, headers, domain):
    response = client.post(
        "/api/sites",
        headers=headers,
        json={"url": domain},
    )

    assert response.status_code == 200

    site_id = response.json()["id"]

    response = client.delete(
        f"/api/sites/{site_id}",
        headers=headers,
    )

    assert response.status_code == 204

    response = client.get(
        "/api/sites",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_delete_missing_site(client, headers):
    response = client.delete(
        "/api/sites/999999999",
        headers=headers,
    )

    assert response.status_code == 404


def test_delete_shared_site(client, headers, domain):
    second_user = {
        "X-User-ID": str(uuid4())
    }

    first = client.post(
        "/api/sites",
        headers=headers,
        json={"url": domain},
    )

    second = client.post(
        "/api/sites",
        headers=second_user,
        json={"url": domain},
    )

    assert first.status_code == 200
    assert second.status_code == 200

    site_id = first.json()["id"]

    assert site_id == second.json()["id"]

    response = client.delete(
        f"/api/sites/{site_id}",
        headers=headers,
    )

    assert response.status_code == 204

    first_list = client.get(
        "/api/sites",
        headers=headers,
    )

    second_list = client.get(
        "/api/sites",
        headers=second_user,
    )

    assert first_list.status_code == 200
    assert second_list.status_code == 200

    assert first_list.json() == []
    assert len(second_list.json()) == 1
    assert second_list.json()[0]["id"] == site_id


def test_cannot_delete_another_user_site(
    client,
    headers,
    domain,
):
    response = client.post(
        "/api/sites",
        headers=headers,
        json={"url": domain},
    )

    assert response.status_code == 200

    site_id = response.json()["id"]

    other_user = {
        "X-User-ID": str(uuid4())
    }

    response = client.delete(
        f"/api/sites/{site_id}",
        headers=other_user,
    )

    assert response.status_code == 404

    response = client.get(
        "/api/sites",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_readd_deleted_site(client, headers, domain):
    response = client.post(
        "/api/sites",
        headers=headers,
        json={"url": domain},
    )

    assert response.status_code == 200

    site_id = response.json()["id"]

    response = client.delete(
        f"/api/sites/{site_id}",
        headers=headers,
    )

    assert response.status_code == 204

    response = client.post(
        "/api/sites",
        headers=headers,
        json={"url": domain},
    )

    assert response.status_code == 200
    assert response.json()["id"] == site_id