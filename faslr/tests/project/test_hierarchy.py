"""Persistence and integrity checks for segment databases."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from faslr.project.hierarchy import (
    VERSION,
    ProjectStore,
)
from faslr.schema import (
    IndexTable,
    ProjectTable,
    ProjectViewTable,
)


@pytest.mark.parametrize("create", (False, True))
def test_unsupported_database(tmp_path: Path, create: bool) -> None:
    """
    Reject an incompatible file without changing its contents.

    Parameters
    ----------
    tmp_path : Path
        Directory containing the existing SQLite database.
    create : bool
        Whether initialization of an empty database is permitted.
    """
    path = tmp_path / "existing.db"
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("CREATE TABLE country (name TEXT)")
        conn.execute("INSERT INTO country VALUES ('USA')")
    original = path.read_bytes()
    with pytest.raises(ValueError, match="Unsupported database format"):
        ProjectStore(path, create=create)
    assert path.read_bytes() == original
    assert list(tmp_path.iterdir()) == [path]


def test_segment_database(tmp_path: Path) -> None:
    """
    Reopen a saved segment and remove its project when it is deleted.

    Parameters
    ----------
    tmp_path : Path
        Directory for the new segment database.
    """
    path = tmp_path / "segments.db"
    store = ProjectStore(path, create=True)
    tables = set(inspect(store.engine).get_table_names())
    assert {"folder", "segment"} <= tables
    assert tables.isdisjoint({"location", "country", "state", "lob"})
    key = store.save("segment", "Auto")
    store.engine.dispose()

    reopened = ProjectStore(path)
    _, segments = reopened.contents()
    assert [(item.segment_id, item.name) for item in segments] == [(key, "Auto")]
    reopened.delete("segment", key)
    with Session(reopened.engine) as session:
        assert session.get(ProjectTable, key) is None
        conn = session.connection()
        assert conn.exec_driver_sql("PRAGMA user_version").scalar_one() == VERSION
        assert conn.exec_driver_sql("PRAGMA foreign_key_check").all() == []
    reopened.engine.dispose()


def test_folder_constraints(tmp_path):
    """
    Reject cyclic moves, missing parents and deletion of nonempty folders.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for the test database.
    """
    store = ProjectStore(tmp_path / "tree.db", create=True)
    with pytest.raises(ValueError):
        store.save("segment", "  ")
    with pytest.raises(ValueError):
        store.save("folder", "Invalid", 555)
    a = store.save("folder", "A")
    b = store.save("folder", "B", a)
    c = store.save("folder", "C", b)
    key = store.save("segment", "Auto", c)
    for parent in (a, c):
        with pytest.raises(IntegrityError):
            store.save("folder", "Bad", parent, a)
    for folder in (a, c):
        with pytest.raises(ValueError):
            store.delete("folder", folder)
    store.save("folder", "C", None, c)
    store.delete("folder", b)
    store.delete("folder", a)
    store.save("segment", "Auto", None, key)
    store.delete("folder", c)
    folders, segments = store.contents()
    assert not folders and segments[0].segment_id == key


@pytest.mark.parametrize("record", (IndexTable, ProjectViewTable))
def test_protect_owned_data(tmp_path, record):
    """
    A segment may not be removed while it owns an index or view.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for the test database.
    record : type[IndexTable] or type[ProjectViewTable]
        Mapped class for the record that prevents deletion.
    """
    store = ProjectStore(tmp_path / "db", create=True)
    key = store.save("segment", "Auto")
    with Session(store.engine) as session, session.begin():
        session.add(record(name="Example", project_id=key))
    with pytest.raises(ValueError):
        store.delete("segment", key)
