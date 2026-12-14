"""Smoke tests for the Prompt 1 scaffold: app boots, health route answers,
config defaults to mock mode with a clean environment."""

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_health_ok() -> None:
    client = TestClient(create_app())
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["mock_mode"] is True
    assert body["single_user_mode"] is True


def test_defaults_are_mock_and_secret_free() -> None:
    settings = Settings()
    assert settings.llm_provider == "mock"
    assert settings.gemini_api_key == ""
    assert settings.daily_cost_limit_usd_est > 0
