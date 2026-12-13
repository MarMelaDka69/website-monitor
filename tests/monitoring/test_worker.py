import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.monitoring import worker
from app.monitoring.storage import MonitoringStatus


@pytest.mark.asyncio
async def test_check_and_save(monkeypatch):
    result = MonitoringStatus(
        status="online",
        status_code=200,
        checked_at=datetime.now(timezone.utc),
    )

    check = AsyncMock(
        return_value=result,
    )

    save = AsyncMock()

    monkeypatch.setattr(
        worker,
        "check_site",
        check,
    )

    monkeypatch.setattr(
        worker,
        "save_status",
        save,
    )

    session = MagicMock()
    redis = MagicMock()

    semaphore = asyncio.Semaphore(2)

    await worker.check_and_save(
        session,
        redis,
        semaphore,
        1,
        "https://example.com",
    )

    check.assert_awaited_once_with(
        session,
        "https://example.com",
    )

    save.assert_awaited_once_with(
        redis,
        1,
        result,
    )


@pytest.mark.asyncio
async def test_one_check_per_site(monkeypatch):
    sites = [
        SimpleNamespace(
            id=1,
            url="https://example.com",
        ),
        SimpleNamespace(
            id=2,
            url="https://github.com",
        ),
    ]

    db_context = MagicMock()

    db_context.__aenter__ = AsyncMock(
        return_value=MagicMock()
    )

    db_context.__aexit__ = AsyncMock(
        return_value=False
    )

    monkeypatch.setattr(
        worker,
        "async_session",
        MagicMock(return_value=db_context),
    )

    monkeypatch.setattr(
        worker,
        "get_all_sites",
        AsyncMock(return_value=sites),
    )

    check = AsyncMock()

    monkeypatch.setattr(
        worker,
        "check_and_save",
        check,
    )

    await worker.run_cycle(
        MagicMock(),
        MagicMock(),
    )

    assert check.await_count == 2

    checked_ids = [
        call.args[3]
        for call in check.await_args_list
    ]

    assert sorted(checked_ids) == [1, 2]


@pytest.mark.asyncio
async def test_concurrency_limit(monkeypatch):
    active = 0
    peak = 0

    async def fake_check(session, url):
        nonlocal active, peak

        active += 1
        peak = max(peak, active)

        try:
            await asyncio.sleep(0.01)

            return MonitoringStatus(
                status="online",
                status_code=200,
                checked_at=datetime.now(timezone.utc),
            )

        finally:
            active -= 1

    monkeypatch.setattr(
        worker,
        "check_site",
        fake_check,
    )

    monkeypatch.setattr(
        worker,
        "save_status",
        AsyncMock(),
    )

    semaphore = asyncio.Semaphore(3)

    await asyncio.gather(*[
        worker.check_and_save(
            MagicMock(),
            MagicMock(),
            semaphore,
            i,
            "https://example.com",
        )
        for i in range(10)
    ])

    assert peak == 3
    assert active == 0


@pytest.mark.asyncio
async def test_worker_handles_save_error(monkeypatch):
    result = MonitoringStatus(
        status="online",
        status_code=200,
        checked_at=datetime.now(timezone.utc),
    )

    monkeypatch.setattr(
        worker,
        "check_site",
        AsyncMock(return_value=result),
    )

    save = AsyncMock(
        side_effect=RuntimeError("Redis unavailable")
    )

    monkeypatch.setattr(
        worker,
        "save_status",
        save,
    )

    semaphore = asyncio.Semaphore(1)

    await worker.check_and_save(
        MagicMock(),
        MagicMock(),
        semaphore,
        1,
        "https://example.com",
    )

    assert save.await_count == 1
    assert not semaphore.locked()


@pytest.mark.asyncio
async def test_empty_monitoring_cycle(monkeypatch):
    db_context = MagicMock()

    db_context.__aenter__ = AsyncMock(
        return_value=MagicMock()
    )

    db_context.__aexit__ = AsyncMock(
        return_value=False
    )

    monkeypatch.setattr(
        worker,
        "async_session",
        MagicMock(return_value=db_context),
    )

    monkeypatch.setattr(
        worker,
        "get_all_sites",
        AsyncMock(return_value=[]),
    )

    check = AsyncMock()

    monkeypatch.setattr(
        worker,
        "check_and_save",
        check,
    )

    await worker.run_cycle(
        MagicMock(),
        MagicMock(),
    )

    check.assert_not_awaited()