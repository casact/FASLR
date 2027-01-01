"""Check test file isolation and SQLite foreign key enforcement."""

import sqlite3
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.pool import ConnectionPoolEntry

from faslr.constants import (
    CONFIG_TEMPLATES_PATH,
    SAMPLE_DB_DEFAULT_PATH,
)
from faslr.utilities import set_sqlite_pragma


def test_config_copy(
    setup_config: Path,
    tmp_path: Path,
) -> None:
    """
    Verify that editing the test configuration leaves the template intact.

    Parameters
    ----------
    setup_config : Path
        Copy of the configuration template.
    tmp_path : Path
        Directory reserved for the current test.
    """
    template = Path(CONFIG_TEMPLATES_PATH)
    original = template.read_bytes()
    assert setup_config.parent == tmp_path
    assert setup_config.read_bytes() == original

    setup_config.write_text("[test]\n")
    assert template.read_bytes() == original
    setup_config.unlink()  # Teardown also accepts a file removed by the test.


def test_database_copy(
    sample_db: str,
    tmp_path: Path,
) -> None:
    """
    Verify that a committed schema change affects only this test's database.

    Parameters
    ----------
    sample_db : str
        Path to the working copy of the sample database.
    tmp_path : Path
        Directory reserved for the current test.
    """
    source = Path(SAMPLE_DB_DEFAULT_PATH)
    original = source.read_bytes()
    database = Path(sample_db)
    assert database.parent == tmp_path
    assert database.read_bytes() == original

    with closing(sqlite3.connect(sample_db)) as connection:
        connection.execute("CREATE TABLE fixture_probe (id INTEGER PRIMARY KEY)")
        connection.commit()
    assert database.read_bytes() != original
    assert source.read_bytes() == original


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
