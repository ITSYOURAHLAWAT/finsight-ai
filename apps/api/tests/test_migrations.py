"""Migration-chain tests against a disposable finsight_test_mig database.

Runs the real Alembic upgrade/downgrade cycle (never the dev database):
head creates users with the expected columns, base drops it, head again
recreates it — proving both directions of chain 0001.
"""

from conftest import run_alembic, table_columns, table_exists

EXPECTED_USER_COLUMNS = {
    "id",
    "email",
    "display_name",
    "hashed_password",
    "is_active",
    "created_at",
    "updated_at",
}


def test_migration_up_down_up(migration_database_url: str) -> None:
    # Fixture already ran `upgrade head`.
    assert table_exists(migration_database_url, "users") is True
    assert table_columns(migration_database_url, "users") == EXPECTED_USER_COLUMNS

    run_alembic(migration_database_url, "downgrade", "base")
    assert table_exists(migration_database_url, "users") is False

    run_alembic(migration_database_url, "upgrade", "head")
    assert table_exists(migration_database_url, "users") is True
    assert table_columns(migration_database_url, "users") == EXPECTED_USER_COLUMNS
