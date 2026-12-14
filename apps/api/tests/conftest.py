"""Integration-test fixtures backed by real, disposable PostgreSQL databases.

Postgres is available locally via Docker Compose and in CI via a service
container. Each fixture creates a scratch database (finsight_test /
finsight_test_mig), migrates it with the real Alembic chain, and drops it
afterwards. The development database is never touched by tests. When no
Postgres is reachable the fixtures skip instead of failing.
"""

import asyncio
import os
import re
import subprocess
import sys
from collections.abc import AsyncIterator, Iterator
from pathlib import Path

import asyncpg
import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.db import get_session
from app.main import create_app
from app.models.user import User

BACKEND_DIR = Path(__file__).resolve().parents[1]
BASE_URL = os.environ.get(
    "FINSIGHT_TEST_DATABASE_URL",
    "postgresql+asyncpg://finsight:finsight@localhost:5432/finsight_test",
)


def _url_for(database: str) -> str:
    # render_as_string(hide_password=False): plain str(URL) masks the
    # password as "***", which Alembic would then use literally and fail
    # authentication. (Caught by the first integration run.)
    return make_url(BASE_URL).set(database=database).render_as_string(hide_password=False)


async def _admin_connect() -> asyncpg.Connection:
    url = make_url(BASE_URL)
    return await asyncpg.connect(
        host=url.host or "localhost",
        port=url.port or 5432,
        user=url.username or "finsight",
        password=url.password or "",
        database="postgres",
        timeout=5,
    )


# Hard allowlist: fixtures may only ever create/drop these scratch databases.
# The development database (`finsight`) and anything else is refused outright,
# even if a future caller passes a different name.
_ALLOWED_SCRATCH_DATABASES = {"finsight_test", "finsight_test_mig"}


def _assert_scratch_database(database: str) -> None:
    if database not in _ALLOWED_SCRATCH_DATABASES or not re.fullmatch(
        r"[a-z_][a-z0-9_]*", database
    ):
        raise ValueError(f"refusing to touch non-scratch database: {database!r}")


async def _reset_database(database: str) -> None:
    _assert_scratch_database(database)
    conn = await _admin_connect()
    try:
        await conn.execute(
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = $1",
            database,
        )
        await conn.execute(f'DROP DATABASE IF EXISTS "{database}"')
        await conn.execute(f'CREATE DATABASE "{database}"')
    finally:
        await conn.close()


async def _drop_database(database: str) -> None:
    _assert_scratch_database(database)
    conn = await _admin_connect()
    try:
        await conn.execute(
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = $1",
            database,
        )
        await conn.execute(f'DROP DATABASE IF EXISTS "{database}"')
    finally:
        await conn.close()


def run_alembic(database_url: str, *args: str) -> None:
    env = {**os.environ, "FINSIGHT_DATABASE_URL": database_url}
    result = subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        cwd=BACKEND_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"alembic {' '.join(args)} failed:\n{result.stderr[-2000:]}")


def _prepare(database: str) -> str:
    try:
        asyncio.run(_reset_database(database))
    except Exception as exc:  # noqa: BLE001 - any connect failure means "skip"
        pytest.skip(f"PostgreSQL not available for integration tests ({type(exc).__name__})")
    url = _url_for(database)
    run_alembic(url, "upgrade", "head")
    return url


def _teardown(database: str, url: str) -> None:
    try:
        run_alembic(url, "downgrade", "base")
    except Exception:  # noqa: BLE001 - best-effort cleanup
        pass
    try:
        asyncio.run(_drop_database(database))
    except Exception:  # noqa: BLE001 - best-effort cleanup
        pass


def table_exists(database_url: str, table: str) -> bool:
    return asyncio.run(_table_exists(database_url, table))


async def _table_exists(database_url: str, table: str) -> bool:
    url = make_url(database_url)
    conn = await asyncpg.connect(
        host=url.host or "localhost",
        port=url.port or 5432,
        user=url.username or "finsight",
        password=url.password or "",
        database=url.database or "postgres",
        timeout=5,
    )
    try:
        return bool(
            await conn.fetchval(
                "SELECT 1 FROM information_schema.tables "
                "WHERE table_schema = 'public' AND table_name = $1",
                table,
            )
        )
    finally:
        await conn.close()


def table_columns(database_url: str, table: str) -> set[str]:
    return asyncio.run(_table_columns(database_url, table))


async def _table_columns(database_url: str, table: str) -> set[str]:
    url = make_url(database_url)
    conn = await asyncpg.connect(
        host=url.host or "localhost",
        port=url.port or 5432,
        user=url.username or "finsight",
        password=url.password or "",
        database=url.database or "postgres",
        timeout=5,
    )
    try:
        rows = await conn.fetch(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_schema = 'public' AND table_name = $1",
            table,
        )
        return {row["column_name"] for row in rows}
    finally:
        await conn.close()


def insert_user_sync(
    database_url: str, email: str, display_name: str = "Other", is_active: bool = True
) -> str:
    return asyncio.run(_insert_user(database_url, email, display_name, is_active))


async def _insert_user(
    database_url: str, email: str, display_name: str, is_active: bool
) -> str:
    engine = create_async_engine(database_url)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with maker() as session:
            user = User(
                email=email,
                display_name=display_name,
                hashed_password=None,
                is_active=is_active,
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)
            return str(user.id)
    finally:
        await engine.dispose()


@pytest.fixture(scope="session")
def test_database_url() -> Iterator[str]:
    url = _prepare("finsight_test")
    yield url
    _teardown("finsight_test", url)


@pytest.fixture
def migration_database_url() -> Iterator[str]:
    url = _prepare("finsight_test_mig")
    yield url
    _teardown("finsight_test_mig", url)


@pytest_asyncio.fixture
async def db_session(test_database_url: str) -> AsyncIterator[AsyncSession]:
    engine = create_async_engine(test_database_url)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with maker() as session:
            yield session
    finally:
        await engine.dispose()


@pytest.fixture
def api_app(test_database_url: str) -> Iterator[object]:
    engine = create_async_engine(test_database_url)
    maker = async_sessionmaker(engine, expire_on_commit=False)

    async def override_get_session() -> AsyncIterator[AsyncSession]:
        async with maker() as session:
            yield session

    app = create_app()
    app.dependency_overrides[get_session] = override_get_session
    yield app
    asyncio.run(engine.dispose())


@pytest.fixture
def api_client(api_app: object) -> Iterator[TestClient]:
    with TestClient(api_app) as client:  # type: ignore[arg-type]
        yield client
