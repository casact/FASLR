"""SQLite storage for the project tree."""

import sqlite3
from collections.abc import (
    Generator,
    Sequence,
)
from contextlib import contextmanager
from pathlib import Path
from typing import (
    Literal,
    overload,
)
from uuid import uuid4

from sqlalchemy import (
    URL,
    create_engine,
    event,
    inspect,
    select,
)
from sqlalchemy.orm import Session
from sqlalchemy.pool import ConnectionPoolEntry

from faslr.schema import (
    Base,
    FolderTable,
    IndexTable,
    ProjectTable,
    ProjectViewTable,
    SegmentTable,
)

type ItemKind = Literal["folder", "segment"]

SCHEMA_VERSION = 1
CURRENT_TABLES = set(Base.metadata.tables)


class ProjectManager:
    """Manage the hierarchy in one database, independent of the active tab."""

    def __init__(
        self,
        filename: str | Path,
        *,
        create: bool = False,
    ) -> None:
        """
        Open a segment database or initialize an empty one.

        Parameters
        ----------
        filename : str or pathlib.Path
            Path to the SQLite database.
        create : bool, optional
            Allow a new or empty database to be initialized. Defaults to false.

        Raises
        ------
        FileNotFoundError
            If the file is missing and creation is disabled.
        ValueError
            If the schema is unsupported or incomplete, or if the file is empty and
            creation is disabled.
        """
        self.path = Path(filename).resolve()
        if not create and not self.path.is_file():
            raise FileNotFoundError(self.path)
        self.engine = create_engine(URL.create("sqlite", database=str(self.path)))
        event.listen(self.engine, "connect", self._enable_constraints)
        with self.engine.begin() as conn:
            version = conn.exec_driver_sql("PRAGMA user_version").scalar_one()
            tables = set(inspect(conn).get_table_names())
            if version == SCHEMA_VERSION:
                if not CURRENT_TABLES <= tables:
                    raise ValueError("Incomplete FASLR database.")
                return
            # An unversioned file may already contain a legacy or unrelated database.
            if version != 0 or tables:
                raise ValueError(
                    "Unsupported database format. Open a segment database or "
                    "create a new database in a separate file."
                )
            if not create:
                raise ValueError("This file is not a FASLR database.")
            # SQLite's default driver does not begin a transaction for DDL.
            conn.exec_driver_sql("BEGIN IMMEDIATE")
            Base.metadata.create_all(conn)
            conn.exec_driver_sql(f"PRAGMA user_version = {SCHEMA_VERSION}")

    @staticmethod
    def _enable_constraints(
        connection: sqlite3.Connection,
        _record: ConnectionPoolEntry,
    ) -> None:
        """
        Enable SQLite foreign key checks for each new connection.

        Parameters
        ----------
        connection : sqlite3.Connection
            Driver connection opened by the engine.
        _record : sqlalchemy.pool.ConnectionPoolEntry
            Pool entry supplied by SQLAlchemy and unused by this listener.
        """
        connection.execute("PRAGMA foreign_keys = ON")

    @contextmanager
    def edit(self) -> Generator[Session]:
        """
        Serialize hierarchy changes and roll back the entire edit on failure.

        Yields
        ------
        sqlalchemy.orm.Session
            Session holding a write transaction until the context exits.
        """
        with Session(self.engine) as session, session.begin():
            # Prevent concurrent writes between validation and saving.
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            yield session

    def contents(self) -> tuple[Sequence[FolderTable], Sequence[SegmentTable]]:
        """
        Return folders and segments ordered by name for the explorer.

        Returns
        -------
        tuple[Sequence[FolderTable], Sequence[SegmentTable]]
            Folders followed by segments, each sorted by name.

        Examples
        --------
        Create one segment at the root and another inside a folder.
        Print the returned tuple to see the list of folders followed by
        the list of segments. Object addresses vary between runs.

        >>> from pathlib import Path
        >>> from pprint import pprint
        >>> from tempfile import TemporaryDirectory
        >>> with TemporaryDirectory() as directory:
        ...     manager = ProjectManager(Path(directory) / "example.db", create=True)
        ...     try:
        ...         personal = manager.save("folder", "Personal Lines")
        ...         _ = manager.save("segment", "Workers Compensation")
        ...         _ = manager.save("segment", "Auto", parent_id=personal)
        ...         result = manager.contents()
        ...     finally:
        ...         manager.engine.dispose()
        >>> pprint(result, width=60)  # doctest: +ELLIPSIS
        ([<faslr.schema.FolderTable object at 0x...>],
         [<faslr.schema.SegmentTable object at 0x...>,
          <faslr.schema.SegmentTable object at 0x...>])

        Unpack the same tuple and use ``folder_id`` to look up each
        segment's folder. A segment with no folder is at the top level.

        >>> folders, segments = result
        >>> names = {folder.folder_id: folder.name for folder in folders}
        >>> for segment in segments:
        ...     print(segment.name, names.get(segment.folder_id, "Top level"), sep=": ")
        Auto: Personal Lines
        Workers Compensation: Top level
        """
        with Session(self.engine) as session:
            return (
                session.scalars(select(FolderTable).order_by(FolderTable.name)).all(),
                session.scalars(select(SegmentTable).order_by(SegmentTable.name)).all(),
            )

    @overload
    def save(
        self,
        kind: Literal["folder"],
        name: str,
        parent_id: int | None = None,
        item_id: int | None = None,
    ) -> int: ...

    @overload
    def save(
        self,
        kind: Literal["segment"],
        name: str,
        parent_id: int | None = None,
        item_id: str | None = None,
    ) -> str: ...

    def save(
        self,
        kind: ItemKind,
        name: str,
        parent_id: int | None = None,
        item_id: int | str | None = None,
    ) -> int | str:
        """
        Create or move and rename an item without replacing its identifier.

        Parameters
        ----------
        kind : str
            Item type, either ``folder`` or ``segment``.
        name : str
            Item name. Leading and trailing whitespace is removed.
        parent_id : int or None, optional
            Destination folder ID, or ``None`` for the top level.
        item_id : int, str or None, optional
            Existing item ID. Omit it to create a new item.

        Returns
        -------
        int or str
            Integer folder ID or segment UUID string.

        Raises
        ------
        ValueError
            If the name is blank, the type is unknown, or the item or destination no
            longer exists.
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
                if isinstance(item, SegmentTable):
                    item.segment_id = str(uuid4())
                    session.add(ProjectTable(project_id=item.segment_id))
                    # The project must exist before SQLite checks the segment's foreign key.
                    session.flush()
                session.add(item)
            else:
                item = session.get(model, item_id)
                if item is None:
                    raise ValueError("This item no longer exists.")
            item.name = name
            setattr(item, parent, parent_id)
            session.flush()
            return item.folder_id if isinstance(item, FolderTable) else item.segment_id

    @staticmethod
    def _fields(kind: ItemKind) -> tuple[type[FolderTable] | type[SegmentTable], str]:
        """
        Return the row type and its optional folder reference.

        Parameters
        ----------
        kind : str
            Item type, either ``folder`` or ``segment``.

        Returns
        -------
        tuple[type[FolderTable] | type[SegmentTable], str]
            Mapped table class and the attribute holding its parent folder ID.

        Raises
        ------
        ValueError
            If the item type is unknown.
        """
        if kind == "folder":
            return FolderTable, "parent_id"
        if kind == "segment":
            return SegmentTable, "folder_id"
        raise ValueError("Unknown item type.")

    def delete(
        self,
        kind: ItemKind,
        item_id: int | str,
    ) -> None:
        """
        Only remove empty folders or segments with no saved work.

        Parameters
        ----------
        kind : str
            Item type, either ``folder`` or ``segment``.
        item_id : int or str
            Folder ID or segment UUID.

        Raises
        ------
        ValueError
            If the type is unknown, the item is missing, the folder has children or the
            segment owns a view or index.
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
                session.execute(
                    ProjectTable.__table__.delete().where(
                        ProjectTable.project_id == item_id
                    )
                )
