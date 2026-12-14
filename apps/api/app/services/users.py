"""User identity + ownership-scoped lookups.

Stage 1 runs a single seeded dev user (DECISIONS.md 2026-12-15); when real
authentication arrives it replaces `get_or_create_dev_user`'s caller, not
the schema or the scoping rules.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.models.base import owned_by
from app.models.user import User


async def get_or_create_dev_user(session: AsyncSession, settings: Settings) -> User:
    """Return the single-user dev identity, creating it on first use.

    Idempotent, including under a concurrent first-boot race: the unique
    email constraint turns a lost race into a re-read.
    """
    result = await session.execute(select(User).where(User.email == settings.dev_user_email))
    user = result.scalar_one_or_none()
    if user is not None:
        return user
    user = User(
        email=settings.dev_user_email,
        display_name=settings.dev_user_name,
        hashed_password=None,
        is_active=True,
    )
    session.add(user)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        result = await session.execute(select(User).where(User.email == settings.dev_user_email))
        existing = result.scalar_one_or_none()
        if existing is None:  # pragma: no cover - only if row vanished mid-race
            raise
        return existing
    await session.refresh(user)
    return user


async def get_visible_user(
    session: AsyncSession, current_user_id: uuid.UUID, requested_id: uuid.UUID
) -> User | None:
    """Fetch a user only if it is visible to the current user (i.e. itself).

    Returns None for other users' records so callers answer 404, never 403.
    """
    stmt = owned_by(select(User).where(User.id == requested_id), User.id, current_user_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()
