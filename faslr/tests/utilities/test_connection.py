"""Verify SQLite constraints through the application session."""

from contextlib import closing

import pytest
from sqlalchemy import (
    select,
    text,
)
from sqlalchemy.exc import IntegrityError

from faslr.database.connection import FaslrConnection
from faslr.database.schema import FolderTable


def test_fk_pragma(sample_db: str) -> None:
    """
    Check automatic foreign key enforcement without calling the listener.

    Parameters
    ----------
    sample_db : str
        Private database containing the project folder hierarchy.
    """
    with closing(FaslrConnection(sample_db)) as db:
        assert db.session.scalar(text("PRAGMA foreign_keys")) == 1

        db.session.add(FolderTable(name="Orphan", parent_id=-1))
        with pytest.raises(IntegrityError, match="FOREIGN KEY constraint failed"):
            db.session.flush()
        db.session.rollback()

        query = select(FolderTable).where(FolderTable.name == "Orphan")
        assert db.session.scalar(query) is None
