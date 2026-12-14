"""Worker readiness-probe tests.

The probe is the seam Prompt 3 plugs job-claiming into, so its three states
are pinned here: queue table absent (today), queue present with pending
rows, and database unreachable.
"""

from typing import cast

from sqlalchemy.ext.asyncio import AsyncConnection, create_async_engine

import worker


class _FakeResult:
    def __init__(self, value: object) -> None:
        self._value = value

    def scalar_one(self) -> object:
        return self._value


class _FakeConnection:
    def __init__(self, results: list[object]) -> None:
        self._results = list(results)
        self.statements: list[str] = []

    async def execute(self, statement: object) -> _FakeResult:
        self.statements.append(str(statement))
        return _FakeResult(self._results.pop(0))


async def test_probe_queue_not_migrated() -> None:
    conn = _FakeConnection([None])
    state, pending = await worker.probe_queue(cast(AsyncConnection, conn))
    assert state == "not_migrated"
    assert pending is None
    assert len(conn.statements) == 1  # no count query against a missing table


async def test_probe_queue_ready_counts_pending_only() -> None:
    conn = _FakeConnection(["processing_jobs", 3])
    state, pending = await worker.probe_queue(cast(AsyncConnection, conn))
    assert state == "ready"
    assert pending == 3
    assert "processing_jobs" in conn.statements[1]
    assert "pending" in conn.statements[1]


async def test_check_readiness_unreachable_database() -> None:
    # Port 1 on localhost refuses immediately; the probe must report the
    # failure (not raise) so the worker loop survives a Postgres restart.
    engine = create_async_engine(
        "postgresql+asyncpg://finsight:finsight@127.0.0.1:1/finsight",
        connect_args={"timeout": 1},
    )
    try:
        report = await worker.check_readiness(engine)
    finally:
        await engine.dispose()
    assert report.db_ok is False
    assert report.queue_state == "unknown"
    assert report.pending_jobs is None
