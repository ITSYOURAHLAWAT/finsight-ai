"""Prompt 2 tests: dev identity, ownership scoping, fail-closed auth seam.

Units that need no database run anywhere; anything touching rows uses the
scratch finsight_test database (see conftest) and skips without Postgres.
"""

import pytest
from conftest import insert_user_sync
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import Settings
from app.models.user import User
from app.services.users import get_or_create_dev_user, get_visible_user


def test_config_defaults_to_single_user_dev_identity() -> None:
    settings = Settings()
    assert settings.single_user_mode is True
    assert settings.dev_user_email == "dev@finsight.local"


def test_me_returns_dev_user_without_password_material(api_client: TestClient) -> None:
    response = api_client.get("/api/v1/me")
    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "dev@finsight.local"
    assert body["is_active"] is True
    assert "hashed_password" not in body


def test_me_seeding_is_idempotent(api_client: TestClient) -> None:
    first = api_client.get("/api/v1/me").json()
    second = api_client.get("/api/v1/me").json()
    assert first["id"] == second["id"]


def test_get_user_self_ok(api_client: TestClient) -> None:
    me = api_client.get("/api/v1/me").json()
    response = api_client.get(f"/api/v1/users/{me['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == me["id"]


def test_get_other_user_returns_404_not_403(
    api_client: TestClient, test_database_url: str
) -> None:
    other_id = insert_user_sync(test_database_url, "other@example.com")
    response = api_client.get(f"/api/v1/users/{other_id}")
    assert response.status_code == 404


def test_single_user_mode_disabled_fails_closed(api_app: FastAPI) -> None:
    from app.core.config import get_settings

    api_app.dependency_overrides[get_settings] = lambda: Settings(single_user_mode=False)
    with TestClient(api_app) as client:
        response = client.get("/api/v1/me")
    assert response.status_code == 401


async def test_get_or_create_dev_user_idempotent(db_session: AsyncSession) -> None:
    settings = Settings()
    first = await get_or_create_dev_user(db_session, settings)
    second = await get_or_create_dev_user(db_session, settings)
    assert first.id == second.id
    count = await db_session.scalar(
        select(func.count()).select_from(User).where(User.email == settings.dev_user_email)
    )
    assert count == 1


async def test_get_visible_user_isolation(db_session: AsyncSession) -> None:
    settings = Settings()
    me = await get_or_create_dev_user(db_session, settings)
    other = User(email="visible-other@example.com", display_name="Other", is_active=True)
    db_session.add(other)
    await db_session.commit()
    await db_session.refresh(other)

    assert await get_visible_user(db_session, me.id, other.id) is None
    visible = await get_visible_user(db_session, me.id, me.id)
    assert visible is not None and visible.id == me.id


async def test_inactive_current_user_rejected(db_session: AsyncSession) -> None:
    db_session.add(
        User(email="inactive@example.com", display_name="Inactive", is_active=False)
    )
    await db_session.commit()
    settings = Settings(dev_user_email="inactive@example.com")
    with pytest.raises(HTTPException) as exc_info:
        await get_current_user(db_session, settings)
    assert exc_info.value.status_code == 401


def test_config_dev_identity_is_overridable() -> None:
    settings = Settings(dev_user_email="someone@example.com", dev_user_name="Someone")
    assert settings.dev_user_email == "someone@example.com"
    assert settings.dev_user_name == "Someone"
