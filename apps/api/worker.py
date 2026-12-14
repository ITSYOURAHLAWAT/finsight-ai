"""Background worker entrypoint.

Stage 1 scope: the worker proves it can reach PostgreSQL and reports the
state of the job queue on every poll. The queue table itself lands in
Prompt 3, at which point this loop claims `processing_jobs` rows with
FOR UPDATE SKIP LOCKED — the probe below is the seam that work plugs into,
not a placeholder sleep.

Security: connection failures are logged by exception *type* only. Message
text from SQLAlchemy/asyncpg can embed the database URL (including the
password); it must never reach the logs.
"""

import asyncio
import logging
import signal
from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, create_async_engine

from app.core.config import Settings, get_settings
from app.core.logging import configure_logging

logger = logging.getLogger("worker")


@dataclass(frozen=True)
class ReadinessReport:
    db_ok: bool
    queue_state: str  # "ready" | "not_migrated" | "unknown"
    pending_jobs: int | None


async def probe_queue(connection: AsyncConnection) -> tuple[str, int | None]:
    """Report job-queue state without assuming the Prompt 3 table exists yet."""
    result = await connection.execute(text("SELECT to_regclass('public.processing_jobs')"))
    if result.scalar_one() is None:
        return "not_migrated", None
    count_result = await connection.execute(
        text("SELECT count(*) FROM processing_jobs WHERE status = 'pending'")
    )
    return "ready", int(count_result.scalar_one())


async def check_readiness(engine: AsyncEngine) -> ReadinessReport:
    """One readiness probe: DB reachable? Queue migrated? How much pending?"""
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
            queue_state, pending_jobs = await probe_queue(connection)
        return ReadinessReport(db_ok=True, queue_state=queue_state, pending_jobs=pending_jobs)
    except Exception as exc:  # noqa: BLE001 - logged by type only, see module docstring
        logger.warning(
            "database unreachable",
            extra={"event": "worker_db_unreachable", "status": type(exc).__name__},
        )
        return ReadinessReport(db_ok=False, queue_state="unknown", pending_jobs=None)


async def run(settings: Settings, stop: asyncio.Event) -> None:
    connect_args: dict[str, object] = {}
    if settings.database_url.startswith("postgresql"):
        connect_args["timeout"] = 5
    engine = create_async_engine(
        settings.database_url, pool_pre_ping=True, connect_args=connect_args
    )
    logger.info(
        "worker started",
        extra={"event": "worker_started", "provider": settings.llm_provider, "status": "polling"},
    )
    try:
        while not stop.is_set():
            report = await check_readiness(engine)
            logger.info(
                "worker readiness probe",
                extra={
                    "event": "worker_readiness",
                    "status": "ok" if report.db_ok else "db_unreachable",
                    "db_ok": report.db_ok,
                    "queue_state": report.queue_state,
                    "pending_jobs": report.pending_jobs,
                },
            )
            try:
                await asyncio.wait_for(stop.wait(), timeout=settings.worker_poll_seconds)
            except asyncio.TimeoutError:
                pass
    finally:
        await engine.dispose()
    logger.info("worker stopped cleanly", extra={"event": "worker_stopped"})


async def _amain() -> None:
    settings = get_settings()
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            loop.add_signal_handler(sig, stop.set)
        except NotImplementedError:  # Windows: fall back to signal.signal
            signal.signal(sig, lambda *_args: stop.set())
    await run(settings, stop)


def main() -> None:
    configure_logging()
    asyncio.run(_amain())


if __name__ == "__main__":
    main()
