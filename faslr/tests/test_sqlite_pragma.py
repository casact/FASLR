"""Check SQLite foreign key enforcement on new SQLAlchemy connections."""

import sqlite3
from contextlib import closing
from unittest.mock import Mock

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.pool import ConnectionPoolEntry

from faslr.utilities import set_sqlite_pragma


@pytest.mark.parametrize(
    "autocommit",
    [
        sqlite3.LEGACY_TRANSACTION_CONTROL,
        False,
        True,
    ],
)
def test_sqlite_foreign_keys(autocommit: int) -> None:
    """
    Check that SQLite rejects orphan rows and retains its transaction mode.

    Parameters
    ----------
    autocommit : int
        SQLite legacy transaction control flag or a Boolean autocommit mode.
    """
    engine = create_engine("sqlite://", connect_args={"autocommit": autocommit})
    try:
        with engine.connect() as connection:
            driver = connection.connection.driver_connection
            assert isinstance(driver, sqlite3.Connection)
            assert driver.autocommit == autocommit
            connection.exec_driver_sql("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
            connection.exec_driver_sql("CREATE TABLE child (id REFERENCES parent(id))")
            connection.exec_driver_sql("INSERT INTO parent VALUES (1)")
            connection.exec_driver_sql("INSERT INTO child VALUES (1)")
            with pytest.raises(IntegrityError, match="FOREIGN KEY constraint failed"):
                connection.exec_driver_sql("INSERT INTO child VALUES (2)")
            assert connection.exec_driver_sql(
                "SELECT id FROM child"
            ).scalars().all() == [1]
    finally:
        engine.dispose()


def test_other_database_driver() -> None:
    """Verify that the global listener sends no SQLite commands to other drivers."""
    driver = Mock()
    set_sqlite_pragma(driver, Mock(spec=ConnectionPoolEntry))
    assert not driver.mock_calls


def test_pragma_error() -> None:
    """
    Verify that a denied pragma raises an error and restores the transaction mode.

    The primary purpose of this test is to verify that the cleanup logic works
    under failure conditions.
    """
    with closing(sqlite3.connect(":memory:", autocommit=False)) as connection:
        connection.set_authorizer(
            lambda action, _arg1, _arg2, _database, _trigger: (
                sqlite3.SQLITE_DENY
                if action == sqlite3.SQLITE_PRAGMA
                else sqlite3.SQLITE_OK
            )
        )
        with pytest.raises(sqlite3.DatabaseError, match="not authorized"):
            set_sqlite_pragma(connection, Mock(spec=ConnectionPoolEntry))
        assert connection.autocommit is False
