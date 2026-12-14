"""Health/system routes — liveness only, no business logic."""

from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(tags=["system"])


@router.get("/health")
def health() -> dict[str, object]:
    """Liveness probe. Deliberately dependency-free: if this fails, fix the
    process first; dependency health belongs in a deeper readiness check."""
    settings = get_settings()
    return {
        "status": "ok",
        "env": settings.env,
        "mock_mode": settings.llm_provider == "mock",
        "single_user_mode": settings.single_user_mode,
    }
