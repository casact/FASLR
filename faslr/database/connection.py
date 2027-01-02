"""Connect the project tree to a database selected through the Qt dialog."""

from __future__ import annotations

import logging
import os
from typing import TYPE_CHECKING

from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QMessageBox,
    QRadioButton,
    QVBoxLayout,
)
from sqlalchemy.exc import SQLAlchemyError

import faslr.database.core as core
from faslr.constants import (
    DEFAULT_DIALOG_PATH,
    QT_FILEPATH_OPTION,
)
from faslr.database import DatabaseManager
from faslr.project.manager import ProjectManager

if TYPE_CHECKING:  # pragma: no cover
    from faslr.__main__ import MainWindow
    from faslr.menu import MainMenuBar


class ConnectionDialog(QDialog):
    """
    Let the user open an existing database or create one.

    Parameters
    ----------
    parent : MainMenuBar, optional
        Menu bar whose window displays the project tree. Without a window,
        the dialog only records the selected path.
    """

    def __init__(
        self,
        parent: MainMenuBar | None = None,
    ) -> None:
        """
        Select the existing database option and connect the dialog buttons.

        Parameters
        ----------
        parent : MainMenuBar, optional
            Menu bar that opened the dialog. Defaults to a standalone dialog.
        """
        super().__init__(parent)
        logging.info("Connection window initialized.")

        self.main_window = parent.main_window if parent is not None else None

        self.setWindowTitle("Connection")
        layout = QVBoxLayout(self)

        self.existing_connection = QRadioButton("Connect to existing database")
        self.existing_connection.setChecked(True)
        layout.addWidget(self.existing_connection)

        self.new_connection = QRadioButton("Create new database")
        layout.addWidget(self.new_connection)

        self.ok_button = QDialogButtonBox.StandardButton.Ok

        self.cancel_button = QDialogButtonBox.StandardButton.Cancel

        button_layout = self.ok_button | self.cancel_button

        self.button_box = QDialogButtonBox(button_layout)

        # noinspection PyUnresolvedReferences
        self.button_box.accepted.connect(self.make_connection)
        # noinspection PyUnresolvedReferences
        self.button_box.rejected.connect(self.reject)

        layout.addWidget(self.button_box)

        self.file_dialog = QFileDialog()

    def make_connection(self) -> None:
        """
        Open the selected database and accept the dialog on success.

        Leave the dialog open if the file picker is cancelled or the database
        cannot be opened. Show a warning for errors.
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
            if self.main_window is not None:
                populate_project_tree(filename, self.main_window)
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
            ProjectManager(filename, create=True).database.close()
        return filename


def populate_project_tree(
    db_filename: str,
    main_window: MainWindow,
) -> None:
    """
    Load the project tree and close tabs belonging to the previous database.

    If the new database fails validation, keep the current tree and tabs.

    Parameters
    ----------
    db_filename : str
        Path to the database to open.
    main_window : MainWindow
        Window whose explorer and tabs should reflect the new connection.

    Raises
    ------
    FileNotFoundError
        If the selected file does not exist.
    ValueError
        If the database is empty or its schema is incomplete or unsupported.
    SQLAlchemyError
        If the database cannot be read.
    """
    manager = ProjectManager(db_filename)
    model = main_window.project_model
    previous = model.manager
    model.load(manager)
    if previous:
        previous.database.close()
        tabs = main_window.analysis_pane
        for i in reversed(range(tabs.count())):
            widget = tabs.widget(i)
            if getattr(widget, "project_id", None) is not None:
                main_window.remove_tab(i)
    main_window.project_pane.expandAll()
    core.set_db(manager.database)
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
        self._database = DatabaseManager(db_path)
        self.engine = self._database.engine
        self.session = self._database.session()

    def close(self) -> None:
        """Close the session and dispose of the engine."""
        try:
            self.session.close()
        finally:
            self._database.close()
