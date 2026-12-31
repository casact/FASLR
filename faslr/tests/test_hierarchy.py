"""Persistence and upgrade checks for segment databases."""

import sqlite3

import pytest
from sqlalchemy import (
    create_engine,
    inspect,
)
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from faslr.hierarchy import (
    VERSION,
    ProjectStore,
)
from faslr.schema import (
    Base,
    IndexTable,
    LegacyBase,
    ProjectViewTable,
)


def legacy_database(path, lob="Auto"):
    """Build a pre-segment database with data owned at each geographic level.

    :param path: Destination for the legacy SQLite file.
    :type path: pathlib.Path
    :param lob: Line of business name. Pass an empty string to test rollback.
    :type lob: str
    :rtype: None
    """
    engine = create_engine(f"sqlite:///{path}")
    Base.metadata.create_all(
        engine,
        tables=[
            table
            for table in Base.metadata.sorted_tables
            if table.name not in {"segment", "folder"}
        ],
    )
    LegacyBase.metadata.create_all(engine)
    with engine.begin() as conn:
        conn.exec_driver_sql(
            "INSERT INTO project (project_id) VALUES ('us'), ('tx'), ('auto')"
        )
        conn.exec_driver_sql("INSERT INTO location VALUES (1, 'country'), (2, 'state')")
        conn.exec_driver_sql("INSERT INTO country VALUES (1, 'us', 1, 'USA')")
        conn.exec_driver_sql("INSERT INTO state VALUES (1, 2, 1, 'tx', 'Texas')")
        conn.exec_driver_sql("INSERT INTO lob VALUES (1, ?, 2, 'auto')", (lob,))
        conn.exec_driver_sql("""INSERT INTO project_view (name, project_id)
            VALUES ('Paid','auto'), ('Reported','tx'), ('Orphan',NULL)""")
        conn.exec_driver_sql(
            "INSERT INTO project_view_data (view_id, paid_loss) VALUES (1, 375)"
        )
        conn.exec_driver_sql(
            """INSERT INTO "index" (name, project_id) VALUES ('Trend','us'), ('Global',NULL)"""
        )
    engine.dispose()


def test_upgrade(tmp_path):
    """Preserve owners, data rows and index scope and upgrade only once.

    :param tmp_path: Temporary directory for the test database and its backups.
    :type tmp_path: pathlib.Path
    :rtype: None
    """
    path = tmp_path / "old.db"
    legacy_database(path)
    ProjectStore(path).engine.dispose()
    store = ProjectStore(path)
    backups = list(tmp_path.glob("old.db.v0-*.bak"))
    assert len(backups) == 1
    with sqlite3.connect(backups[0]) as backup:
        assert backup.execute("PRAGMA user_version").fetchone() == (0,)
        assert backup.execute("SELECT count(*) FROM project_view").fetchone() == (3,)
    folders, segments = store.contents()
    paths = {f.name: f for f in folders}
    assert paths["Texas"].parent_id == paths["USA"].folder_id
    owners = {s.segment_id: s for s in segments}
    assert len(owners) == 4
    assert owners["auto"].folder_id == paths["Texas"].folder_id
    assert owners["tx"].name == "Texas"
    assert owners["us"].name == "USA"
    with store.engine.connect() as conn:
        assert conn.exec_driver_sql("PRAGMA user_version").scalar() == VERSION
        assert conn.exec_driver_sql("PRAGMA foreign_key_check").all() == []
        assert conn.exec_driver_sql(
            "SELECT project_id,paid_loss FROM project_view JOIN project_view_data USING(view_id)"
        ).one() == ("auto", 375)
        assert (
            conn.exec_driver_sql(
                "SELECT project_id FROM project_view WHERE name='Reported'"
            ).scalar()
            == "tx"
        )
        assert (
            conn.exec_driver_sql(
                "SELECT project_id FROM \"index\" WHERE name='Trend'"
            ).scalar()
            == "us"
        )
        assert (
            conn.exec_driver_sql(
                "SELECT project_id FROM \"index\" WHERE name='Global'"
            ).scalar()
            is None
        )
        orphan = conn.exec_driver_sql(
            "SELECT project_id FROM project_view WHERE name='Orphan'"
        ).scalar()
        assert owners[orphan].name == "Unassigned views"


def test_upgrade_rolls_back(tmp_path):
    """A failed import leaves the legacy schema and all its contents intact.

    :param tmp_path: Temporary directory for the test database and its backups.
    :type tmp_path: pathlib.Path
    :rtype: None
    """
    path = tmp_path / "old.db"
    legacy_database(path, lob="")
    with pytest.raises(IntegrityError):
        ProjectStore(path)
    with sqlite3.connect(path) as conn:
        assert conn.execute("PRAGMA user_version").fetchone() == (0,)
        assert not conn.execute(
            "SELECT name FROM sqlite_master WHERE name IN ('folder','segment')"
        ).fetchall()
        assert conn.execute(
            "SELECT project_id FROM project_view WHERE name='Orphan'"
        ).fetchone() == (None,)


def test_folder_constraints(tmp_path):
    """Reject cyclic moves, missing parents and deletion of nonempty folders.

    :param tmp_path: Temporary directory for the test database and its backups.
    :type tmp_path: pathlib.Path
    :rtype: None
    """
    store = ProjectStore(tmp_path / "tree.db", create=True)
    assert "country" not in inspect(store.engine).get_table_names()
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
    """A segment may not be removed while it owns an index or view.

    :param tmp_path: Temporary directory for the test database and its backups.
    :type tmp_path: pathlib.Path
    :param record: Mapped class for the record that prevents deletion.
    :type record: type[IndexTable] or type[ProjectViewTable]
    :rtype: None
    """
    store = ProjectStore(tmp_path / "db", create=True)
    key = store.save("segment", "Auto")
    with Session(store.engine) as session, session.begin():
        session.add(record(name="Example", project_id=key))
    with pytest.raises(ValueError):
        store.delete("segment", key)


def test_moved_legacy_segment_stays_at_root(tmp_path):
    """Reopening must not rebuild the former geographic path.

    :param tmp_path: Temporary directory for the test database and its backups.
    :type tmp_path: pathlib.Path
    :rtype: None
    """
    path = tmp_path / "old.db"
    legacy_database(path)
    store = ProjectStore(path)
    store.save("segment", "Motor", None, "auto")
    store.engine.dispose()
    reopened = ProjectStore(path)
    _, segments = reopened.contents()
    moved = next(s for s in segments if s.segment_id == "auto")
    assert moved.name == "Motor"
    assert moved.folder_id is None
    with reopened.engine.connect() as conn:
        assert (
            conn.exec_driver_sql(
                "SELECT project_id FROM project_view WHERE view_id=1"
            ).scalar()
            == "auto"
        )
