"""Own the SQLAlchemy engine for one FASLR database."""

from importlib import import_module
from pathlib import Path

import sqlalchemy as sa
from sqlalchemy.orm import sessionmaker

from faslr.constants import DB_NOT_FOUND_TEXT

# Register the SQLite foreign key listener before opening any connections.
import_module("faslr.utilities")


class DatabaseManager:
    """
    Share one engine across independent units of work.

    Attributes
    ----------
    path : pathlib.Path
        Absolute path to the SQLite file.
    engine : sqlalchemy.engine.Engine
        Engine shared by the database's sessions.
    session : sqlalchemy.orm.sessionmaker
        Factory for independent sessions bound to this engine.
    """

    def __init__(
        self,
        path: str | Path,
        *,
        create: bool = False,
    ) -> None:
        """
        Configure an engine without checking out a connection.

        Parameters
        ----------
        path : str or pathlib.Path
            SQLite file to open.
        create : bool, optional
            Allow SQLite to create a missing file on first use. Defaults to false.

        Raises
        ------
        FileNotFoundError
            If the file is missing and creation is disabled.
        """
        self.path = Path(path).resolve()
        if not create and not self.path.is_file():
            raise FileNotFoundError(DB_NOT_FOUND_TEXT)
        self.engine = sa.create_engine(sa.URL.create("sqlite", database=str(self.path)))
        self.session = sessionmaker(bind=self.engine)

    def close(self) -> None:
        """Dispose of the pool after all users have closed their sessions."""
        self.engine.dispose()
