"""Shared FastAPI dependencies.

`get_current_user` is the single seam where real authentication will plug
in. In single-user mode it resolves the seeded dev user; with single-user
mode disabled it fails closed (401) rather than pretending an anonymous
caller is authenticated.
"""

from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.db import get_session
from app.models.user import User
from app.services.users import get_or_create_dev_user


async def get_current_user(
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> User:
    if not settings.single_user_mode:
        raise HTTPException(
            status_code=401,
            detail="Real authentication is not configured in this build",
        )
    user = await get_or_create_dev_user(session, settings)
    if not user.is_active:
        raise HTTPException(status_code=401, detail="User account is inactive")
    return user
