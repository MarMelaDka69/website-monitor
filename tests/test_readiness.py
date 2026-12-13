from unittest.mock import AsyncMock

import pytest

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


@pytest.mark.parametrize(
    "postgres, redis, expected_code",
    [
        (True, True, 200),
        (False, True, 503),
        (True, False, 503),
        (False, False, 503),
    ],
)
def test_readiness(
    monkeypatch,
    postgres,
    redis,
    expected_code,
):
    monkeypatch.setattr(
        "app.core.health.check_postgres",
        AsyncMock(return_value=postgres),
    )

    monkeypatch.setattr(
        "app.core.health.check_redis",
        AsyncMock(return_value=redis),
    )

    response = client.get("/ready")

    assert response.status_code == expected_code

    data = response.json()

    assert data["postgres"] == (
        "ok" if postgres else "unavailable"
    )

    assert data["redis"] == (
        "ok" if redis else "unavailable"
    )

    assert data["status"] == (
        "ok"
        if postgres and redis
        else "degraded"
    )