"""SQLAlchemy declarative base.

Tables land from Stage 1 Prompt 2 onward (users/documents first, per
ARCHITECTURE.md). The base and naming conventions are fixed now so every
migration from the first one onward is consistent.
"""

import uuid
from typing import Any

from sqlalchemy import MetaData, Select
from sqlalchemy.orm import DeclarativeBase

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def owned_by(stmt: Select[Any], owner_column: Any, owner_id: uuid.UUID) -> Select[Any]:
    """Restrict a SELECT to rows owned by one user.

    Every owner-scoped query goes through here (MASTER_PROMPT.md §10:
    document ownership checks). Cross-user records must surface as
    "not found", never as a permission error that confirms existence.
    """
    return stmt.where(owner_column == owner_id)
