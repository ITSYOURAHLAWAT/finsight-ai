"""User routes: current identity + ownership-scoped lookup.

Cross-user lookups return 404 (not 403) so existence of other users'
records is never confirmed.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.db import get_session
from app.models.user import User
from app.schemas.user import UserPublic
from app.services.users import get_visible_user

router = APIRouter(tags=["users"])


@router.get("/me", response_model=UserPublic)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.get("/users/{user_id}", response_model=UserPublic)
async def get_user(
    user_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> User:
    user = await get_visible_user(session, current_user.id, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user
