"""Models package. Importing this package registers every model on
Base.metadata (Alembic's env relies on that)."""

from app.models.user import User

__all__ = ["User"]
