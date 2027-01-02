"""Persistence and integrity checks for segment databases."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from faslr.database.schema import (
    IndexTable,
    ProjectTable,
    ProjectViewTable,
)
from faslr.project.manager import (
    SCHEMA_VERSION,
    ProjectManager,
)


@pytest.mark.parametrize("create", (False, True))
def test_unsupported_database(
    tmp_path: Path,
    create: bool,
) -> None:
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
        ProjectManager(path, create=create)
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
    manager = ProjectManager(path, create=True)
    tables = set(inspect(manager.engine).get_table_names())
    assert {"folder", "segment"} <= tables
    assert tables.isdisjoint({"location", "country", "state", "lob"})
    key = manager.save("segment", "Auto")
    manager.engine.dispose()

    reopened = ProjectManager(path)
    _, segments = reopened.contents()
    assert [(item.segment_id, item.name) for item in segments] == [(key, "Auto")]
    reopened.delete("segment", key)
    with Session(reopened.engine) as session:
        assert session.get(ProjectTable, key) is None
        conn = session.connection()
        assert (
            conn.exec_driver_sql("PRAGMA user_version").scalar_one() == SCHEMA_VERSION
        )
        assert conn.exec_driver_sql("PRAGMA foreign_key_check").all() == []
    reopened.engine.dispose()


def test_unknown_item_kind() -> None:
    """Reject an unknown item type before choosing a database table."""
    with pytest.raises(ValueError, match="Unknown item type"):
        ProjectManager._fields("unknown")


def test_folder_constraints(tmp_path: Path) -> None:
    """
    Reject cyclic moves, missing parents and deletion of nonempty folders.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for the test database.
    """
    manager = ProjectManager(tmp_path / "tree.db", create=True)
    with pytest.raises(ValueError):
        manager.save("segment", "  ")
    with pytest.raises(ValueError):
        manager.save("folder", "Invalid", 555)
    a = manager.save("folder", "A")
    b = manager.save("folder", "B", a)
    c = manager.save("folder", "C", b)
    key = manager.save("segment", "Auto", c)
    for parent in (a, c):
        with pytest.raises(IntegrityError):
            manager.save("folder", "Bad", parent, a)
    for folder in (a, c):
        with pytest.raises(ValueError):
            manager.delete("folder", folder)
    manager.save("folder", "C", None, c)
    manager.delete("folder", b)
    manager.delete("folder", a)
    manager.save("segment", "Auto", None, key)
    manager.delete("folder", c)
    folders, segments = manager.contents()
    assert not folders and segments[0].segment_id == key


@pytest.mark.parametrize("record", (IndexTable, ProjectViewTable))
def test_protect_owned_data(
    tmp_path: Path,
    record: type[IndexTable] | type[ProjectViewTable],
) -> None:
    """
    A segment may not be removed while it owns an index or view.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for the test database.
    record : type[IndexTable] or type[ProjectViewTable]
        Mapped class for the record that prevents deletion.
    """
    manager = ProjectManager(tmp_path / "db", create=True)
    key = manager.save("segment", "Auto")
    with Session(manager.engine) as session, session.begin():
        session.add(record(name="Example", project_id=key))
    with pytest.raises(ValueError):
        manager.delete("segment", key)
