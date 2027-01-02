from __future__ import annotations

import logging
import os
from typing import TYPE_CHECKING

import sqlalchemy as sa
from PyQt6.QtCore import QEvent
from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QMessageBox,
    QRadioButton,
    QVBoxLayout,
)
from sqlalchemy.engine.base import Connection
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.session import Session

import faslr.core as core
from faslr.constants import (
    DB_NOT_FOUND_TEXT,
    DEFAULT_DIALOG_PATH,
    QT_FILEPATH_OPTION,
)
from faslr.project.manager import ProjectManager

if TYPE_CHECKING:  # pragma: no cover
    from faslr.__main__ import MainWindow
    from faslr.menu import MainMenuBar


class ConnectionDialog(QDialog):
    """A dialog for creating or opening a database."""

    def __init__(
        self,
        parent: MainMenuBar | None = None,
    ) -> None:
        super().__init__(parent)
        logging.info("Connection window initialized.")

        self.parent = parent

        self.setWindowTitle("Connection")
        self.layout = QVBoxLayout()

        self.existing_connection = QRadioButton("Connect to existing database")
        self.existing_connection.setChecked(True)
        self.layout.addWidget(self.existing_connection)

        self.new_connection = QRadioButton("Create new database")
        self.layout.addWidget(self.new_connection)

        self.ok_button = QDialogButtonBox.StandardButton.Ok

        self.cancel_button = QDialogButtonBox.StandardButton.Cancel

        button_layout = self.ok_button | self.cancel_button

        self.button_box = QDialogButtonBox(button_layout)

        # noinspection PyUnresolvedReferences
        self.button_box.accepted.connect(
            lambda menu_bar=parent: self.make_connection(menu_bar)
        )
        # noinspection PyUnresolvedReferences
        self.button_box.rejected.connect(self.reject)

        self.layout.addWidget(self.button_box)
        self.setLayout(self.layout)

        self.file_dialog = QFileDialog()

    def make_connection(
        self,
        menu_bar: MainMenuBar | None,
    ) -> None:
        """
        Create or open the database selected in the dialog.

        Parameters
        ----------
        menu_bar : MainMenuBar
            Menu bar of the window requesting the connection.
        """
        try:
            if self.new_connection.isChecked():
                filename = self.create_new_db()
            else:
                filename = self.file_dialog.getOpenFileName(
                    self,
                    "Open database",
                    DEFAULT_DIALOG_PATH,
                    "SQLite database (*.db);;All files (*)",
                    options=QT_FILEPATH_OPTION,
                )[0]
            if not filename:
                return
            if menu_bar:
                populate_project_tree(filename, menu_bar.parent)
            else:
                core.set_db(filename)
            self.accept()
        except (ValueError, OSError, SQLAlchemyError) as error:
            QMessageBox.warning(self, "Cannot open database", str(error))

    def create_new_db(self) -> str:
        """
        Initialize a new database at the destination confirmed by the user.

        Returns
        -------
        str
            Selected database path, or an empty string if the user cancels.
        """
        filename = QFileDialog.getSaveFileName(
            self,
            "New database",
            DEFAULT_DIALOG_PATH,
            "SQLite database (*.db)",
            options=QT_FILEPATH_OPTION,
        )[0]
        if filename:
            if os.path.isfile(filename):
                os.remove(filename)
            ProjectManager(filename, create=True).engine.dispose()
        return filename

    def reject(self) -> None:
        """Close the connection dialog when the user cancels."""
        logging.info("User pressed cancel on connection window.")

        self.close()

    def closeEvent(self, event: QEvent) -> None:
        """
        Close the connection dialog.

        Parameters
        ----------
        event : QEvent
            Close event sent to the window.
        """
        logging.info("Connection window closed.")

        event.accept()  # let the window close


def populate_project_tree(
    db_filename: str,
    main_window: MainWindow,
) -> None:
    """
    Switch the explorer only after the database opens successfully.

    Parameters
    ----------
    db_filename : str
        Path to the database to open.
    main_window : MainWindow
        Window whose explorer and tabs should reflect the new connection.
    """
    manager = ProjectManager(db_filename)
    model = main_window.project_model
    previous = model.manager
    model.load(manager)
    if previous:
        previous.engine.dispose()
        tabs = main_window.analysis_pane
        for i in reversed(range(tabs.count())):
            widget = tabs.widget(i)
            if getattr(widget, "project_id", None) is not None:
                main_window.remove_tab(i)
    main_window.project_pane.expandAll()
    core.set_db(db_filename)
    core.connection_established = True
    main_window.connection_established = True
    main_window.db = db_filename
    main_window.menu_bar.toggle_project_actions()


class FaslrConnection:
    """
    Create a session for an existing SQLite file.

    Parameters
    ----------
    db_path : str
        Path to the existing database file.

    Attributes
    ----------
    engine : sqlalchemy.engine.Engine
        Engine bound to the session.
    session : sqlalchemy.orm.Session
        Session for ORM and Core statements. It acquires a connection on first use.

    Raises
    ------
    FileNotFoundError
        If the path does not point to a file.
    """

    def __init__(
        self,
        db_path: str,
    ) -> None:
        """
        Validate the file path and bind a session to the SQLite engine.

        Parameters
        ----------
        db_path : str
            Path to the existing SQLite file.
        """
        if not os.path.isfile(db_path):
            raise FileNotFoundError(DB_NOT_FOUND_TEXT)

        url = sa.URL.create("sqlite", database=db_path)
        self.engine = sa.create_engine(url, echo=True)
        self.session = Session(self.engine)

    def close(self) -> None:
        """Close the session and dispose of the engine."""
        try:
            self.session.close()
        finally:
            self.engine.dispose()


def connect_db(db_path: str) -> tuple[Session, Connection]:
    """
    Open an existing SQLite file without changing the active database.

    The session and connection share an engine and manage separate
    transactions. Close both and dispose of the engine after use.

    Parameters
    ----------
    db_path : str
        Path to the SQLite database.

    Returns
    -------
    tuple[Session, Connection]
        SQLAlchemy session and open connection to the database.

    Raises
    ------
    FileNotFoundError
        If the path does not point to a file.
    sqlalchemy.exc.SQLAlchemyError
        If SQLAlchemy cannot open the database.
    """
    if not os.path.isfile(db_path):
        raise FileNotFoundError(DB_NOT_FOUND_TEXT)

    # A literal question mark in a filename must not start a URL query.
    url = sa.URL.create("sqlite", database=db_path)
    engine = sa.create_engine(url, echo=True)
    return sessionmaker(bind=engine)(), engine.connect()
