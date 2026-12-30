"""SQLite storage for the segment explorer and upgrades from geographic projects."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from sqlalchemy import (
    URL,
    create_engine,
    event,
    inspect,
    select,
)
from sqlalchemy.orm import Session

from faslr.schema import (
    Base,
    CountryTable,
    FolderTable,
    IndexTable,
    LegacyBase,
    LOBTable,
    ProjectTable,
    ProjectViewTable,
    SegmentTable,
    StateTable,
)

VERSION = 1
LEGACY_TABLES = set(LegacyBase.metadata.tables)
CURRENT_TABLES = set(Base.metadata.tables)


def _backup(connection, path):
    """Take a consistent SQLite snapshot, including any committed WAL pages."""
    with NamedTemporaryFile(
        dir=path.parent, prefix=path.name + ".v0-", suffix=".bak", delete=False
    ) as file:
        destination = sqlite3.connect(file.name)
        try:
            connection.connection.driver_connection.backup(destination)
        finally:
            destination.close()


def _migrate(session):
    """Map the old geography to folders without changing any view or index IDs."""
    owners = set(
        session.scalars(
            select(ProjectViewTable.project_id).union(
                select(IndexTable.project_id).where(IndexTable.project_id.is_not(None))
            )
        )
    )
    if None in owners:
        # Old standalone imports had no project ID.
        recovered = str(uuid4())
        session.add(ProjectTable(project_id=recovered))
        session.flush()
        session.query(ProjectViewTable).filter_by(project_id=None).update(
            {"project_id": recovered}
        )
        session.add(SegmentTable(segment_id=recovered, name="Unassigned views"))
        owners.remove(None)
    countries = {}
    states = {}
    mapped = set()

    def add_folder(name, parent, project_id):
        folder = FolderTable(name=name, parent_id=parent)
        session.add(folder)
        session.flush()
        if project_id in owners:
            session.add(
                SegmentTable(
                    segment_id=project_id, name=name, folder_id=folder.folder_id
                )
            )
            mapped.add(project_id)
        return folder.folder_id

    for country in session.scalars(select(CountryTable)):
        countries[country.country_id] = add_folder(
            country.country_name, None, country.project_id
        )
    for state in session.scalars(select(StateTable)):
        states[state.location_id] = add_folder(
            state.state_name, countries.get(state.country_id), state.project_id
        )
    for lob in session.scalars(select(LOBTable)):
        session.add(
            SegmentTable(
                segment_id=lob.project_id,
                folder_id=states.get(lob.location_id),
                name=lob.lob_type,
            )
        )
        mapped.add(lob.project_id)
    for owner in owners - mapped:
        session.add(SegmentTable(segment_id=owner, name=f"Recovered {owner}"))
    session.flush()


class ProjectStore:
    """Manage the hierarchy in one database, independent of the active tab."""

    def __init__(self, filename, *, create=False):
        self.path = Path(filename).resolve()
        if not create and not self.path.is_file():
            raise FileNotFoundError(self.path)
        self.engine = create_engine(URL.create("sqlite", database=str(self.path)))
        event.listen(self.engine, "connect", self._enable_constraints)
        with self.engine.begin() as conn:
            version = conn.exec_driver_sql("PRAGMA user_version").scalar_one()
            tables = set(
                conn.exec_driver_sql(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).scalars()
            )
            if version == VERSION:
                if not CURRENT_TABLES <= tables:
                    raise ValueError("Incomplete FASLR database.")
                return
            if version != 0:
                raise ValueError(f"Unsupported database version {version}.")
            if CURRENT_TABLES <= tables:
                # A database created directly with Base.metadata.create_all.
                conn.exec_driver_sql(f"PRAGMA user_version = {VERSION}")
                return
            if tables:
                required = LEGACY_TABLES | {"project", "project_view", "index"}
                if not required <= tables or tables.intersection({"folder", "segment"}):
                    raise ValueError("Unrecognized FASLR database.")
                try:
                    _backup(conn, self.path)
                except sqlite3.Error as error:
                    raise ValueError(
                        f"Could not back up {self.path.name}: {error}"
                    ) from error
            elif not create:
                raise ValueError("This file is not a FASLR database.")
            # SQLite's default driver does not begin a transaction for DDL.
            conn.exec_driver_sql("BEGIN IMMEDIATE")
            Base.metadata.create_all(conn)
            if tables:
                with Session(conn) as session:
                    _migrate(session)
                    session.commit()
            conn.exec_driver_sql(f"PRAGMA user_version = {VERSION}")

    @staticmethod
    def _enable_constraints(connection, _record):
        connection.execute("PRAGMA foreign_keys = ON")

    @contextmanager
    def edit(self):
        """Serialize hierarchy changes and roll back the entire edit on failure."""
        with Session(self.engine) as session, session.begin():
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            yield session

    def contents(self):
        """Return folders and segments ordered by name for the explorer."""
        with Session(self.engine) as session:
            return (
                session.scalars(select(FolderTable).order_by(FolderTable.name)).all(),
                session.scalars(select(SegmentTable).order_by(SegmentTable.name)).all(),
            )

    def save(self, kind, name, parent_id=None, item_id=None):
        """Create or move and rename an item without replacing its identifier."""
        name = name.strip()
        if not name:
            raise ValueError("Enter a name.")
        model, parent = self._fields(kind)
        with self.edit() as session:
            if parent_id is not None and session.get(FolderTable, parent_id) is None:
                raise ValueError("The destination folder no longer exists.")
            if item_id is None:
                item = model()
                if kind == "segment":
                    item.segment_id = str(uuid4())
                    session.add(ProjectTable(project_id=item.segment_id))
                    session.flush()
                session.add(item)
            else:
                item = session.get(model, item_id)
                if item is None:
                    raise ValueError("This item no longer exists.")
            item.name = name
            setattr(item, parent, parent_id)
            session.flush()
            return item.folder_id if kind == "folder" else item.segment_id

    @staticmethod
    def _fields(kind):
        """Return the row type and its optional folder reference."""
        if kind == "folder":
            return FolderTable, "parent_id"
        if kind == "segment":
            return SegmentTable, "folder_id"
        raise ValueError("Unknown item type.")

    def delete(self, kind, item_id):
        """Only remove empty folders or segments with no saved work."""
        model, _ = self._fields(kind)
        with self.edit() as session:
            item = session.get(model, item_id)
            if item is None:
                raise ValueError("This item no longer exists.")
            if kind == "folder":
                if (
                    session.query(FolderTable).filter_by(parent_id=item_id).first()
                    or session.query(SegmentTable).filter_by(folder_id=item_id).first()
                ):
                    raise ValueError("Move the contents out of this folder first.")
            else:
                if (
                    session.query(ProjectViewTable)
                    .filter_by(project_id=item_id)
                    .first()
                    or session.query(IndexTable).filter_by(project_id=item_id).first()
                ):
                    raise ValueError("This segment still owns data views or indices.")
            session.delete(item)
            session.flush()
            if kind == "segment":
                # A migrated project can still be referenced by a legacy LOB.
                if (
                    not inspect(session.connection()).has_table("lob")
                    or not session.query(LOBTable).filter_by(project_id=item_id).first()
                ):
                    session.execute(
                        ProjectTable.__table__.delete().where(
                            ProjectTable.project_id == item_id
                        )
                    )
