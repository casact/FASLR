"""Verify SQLite constraints through the application's database interfaces."""

import sqlite3
from contextlib import closing

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from faslr.connection import FaslrConnection


def test_fk_pragma(sample_db: str) -> None:
    """
    Check automatic foreign key enforcement without calling the listener.

    Parameters
    ----------
    sample_db : str
        Private database containing the project folder hierarchy.
    """
    with closing(FaslrConnection(sample_db)) as db:
        driver = db.raw_connection.driver_connection
        assert isinstance(driver, sqlite3.Connection)
        assert driver.execute("PRAGMA foreign_keys").fetchone() == (1,)
        assert db.session.scalar(text("PRAGMA foreign_keys")) == 1

        with pytest.raises(IntegrityError, match="FOREIGN KEY constraint failed"):
            db.connection.exec_driver_sql(
                "INSERT INTO folder (name, parent_id) VALUES ('Orphan', -1)"
            )
        db.connection.rollback()
        query = "SELECT count(*) FROM folder WHERE name = 'Orphan'"
        assert db.connection.exec_driver_sql(query).scalar_one() == 0
