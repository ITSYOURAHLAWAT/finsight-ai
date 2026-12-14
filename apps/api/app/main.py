"""FastAPI application factory.

Scope so far: app factory + health (Prompt 1), dev identity + ownership
(Prompt 2). Upload/jobs (Prompt 3) and domain routes land stage by stage —
this file stays thin on purpose.
"""

from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.users import router as users_router
from app.core.config import get_settings
from app.core.logging import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging()
    app = FastAPI(
        title="FinSight AI API",
        description="Agentic financial intelligence & due diligence platform.",
        version="0.1.0",
    )
    app.state.settings = settings
    app.include_router(health_router, prefix="/api/v1")
    app.include_router(users_router, prefix="/api/v1")
    return app


app = create_app()
