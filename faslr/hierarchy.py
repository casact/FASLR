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
    """Take a consistent SQLite snapshot, including any committed WAL pages.

    :param connection: Open connection to the legacy database.
    :type connection: sqlalchemy.engine.Connection
    :param path: Source database path. The backup is written beside it.
    :type path: pathlib.Path
    :rtype: None
    :raises sqlite3.Error: If SQLite cannot copy the database.
    """
    with NamedTemporaryFile(
        dir=path.parent, prefix=path.name + ".v0-", suffix=".bak", delete=False
    ) as file:
        destination = sqlite3.connect(file.name)
        try:
            connection.connection.driver_connection.backup(destination)
        finally:
            destination.close()


def _migrate(session):
    """Map the old geography to folders without changing any view or index IDs.

    :param session: Session bound to the current upgrade transaction.
    :type session: sqlalchemy.orm.Session
    :rtype: None
    """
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
        """Create a geographic folder and a segment if the project owns data.

        :param name: Country or state name.
        :type name: str
        :param parent: Country folder ID for a state, or ``None`` for a country.
        :type parent: int or None
        :param project_id: Legacy project ID to preserve for existing views and indices.
        :type project_id: str
        :return: Database ID of the newly inserted folder.
        :rtype: int
        """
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
        """Open a database and back up legacy projects before upgrading them.

        :param filename: Path to the SQLite database.
        :type filename: str or pathlib.Path
        :param create: Allow a new or empty database to be initialized. Defaults to
            false.
        :type create: bool
        :rtype: None
        :raises FileNotFoundError: If the file is missing and creation is disabled.
        :raises ValueError: If the schema is unsupported or incomplete, the file is
            empty and creation is disabled, or SQLite cannot back up the database.
        """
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
        """Enable SQLite foreign key checks for each new connection.

        :param connection: Driver connection opened by the engine.
        :type connection: sqlite3.Connection
        :param _record: Pool entry supplied by SQLAlchemy and unused by this listener.
        :type _record: sqlalchemy.pool.ConnectionPoolEntry
        :rtype: None
        """
        connection.execute("PRAGMA foreign_keys = ON")

    @contextmanager
    def edit(self):
        """Serialize hierarchy changes and roll back the entire edit on failure.

        :yields: Session holding a write transaction until the context exits.
        :ytype: sqlalchemy.orm.Session
        """
        with Session(self.engine) as session, session.begin():
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            yield session

    def contents(self):
        """Return folders and segments ordered by name for the explorer.

        :return: Folders followed by segments, each sorted by name.
        :rtype: tuple[list[FolderTable], list[SegmentTable]]
        """
        with Session(self.engine) as session:
            return (
                session.scalars(select(FolderTable).order_by(FolderTable.name)).all(),
                session.scalars(select(SegmentTable).order_by(SegmentTable.name)).all(),
            )

    def save(self, kind, name, parent_id=None, item_id=None):
        """Create or move and rename an item without replacing its identifier.

        :param kind: Item type, either ``folder`` or ``segment``.
        :type kind: str
        :param name: Item name. Leading and trailing whitespace is removed.
        :type name: str
        :param parent_id: Destination folder ID, or ``None`` for the top level.
        :type parent_id: int or None
        :param item_id: Existing item ID. Omit it to create a new item.
        :type item_id: int, str or None
        :return: Integer folder ID or segment UUID string.
        :rtype: int or str
        :raises ValueError: If the name is blank, the type is unknown, or the item or
            destination no longer exists.
        """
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
        """Return the row type and its optional folder reference.

        :param kind: Item type, either ``folder`` or ``segment``.
        :type kind: str
        :return: Mapped table class and the attribute holding its parent folder ID.
        :rtype: tuple[type[FolderTable] | type[SegmentTable], str]
        :raises ValueError: If the item type is unknown.
        """
        if kind == "folder":
            return FolderTable, "parent_id"
        if kind == "segment":
            return SegmentTable, "folder_id"
        raise ValueError("Unknown item type.")

    def delete(self, kind, item_id):
        """Only remove empty folders or segments with no saved work.

        :param kind: Item type, either ``folder`` or ``segment``.
        :type kind: str
        :param item_id: Folder ID or segment UUID.
        :type item_id: int or str
        :rtype: None
        :raises ValueError: If the type is unknown, the item is missing, the folder has
            children or the segment owns a view or index.
        """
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
