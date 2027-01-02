import os
from contextlib import closing
from pathlib import Path

import pytest
from pynput.keyboard import (
    Controller,
    Key,
)
from PyQt6.QtCore import (
    Qt,
    QTimer,
)
from PyQt6.QtWidgets import QApplication
from pytestqt.qtbot import QtBot
from sqlalchemy import text
from sqlalchemy.engine.base import Connection
from sqlalchemy.orm.session import Session

from faslr.__main__ import MainWindow
from faslr.connection import (
    ConnectionDialog,
    FaslrConnection,
    connect_db,
)
from faslr.constants import (
    DB_NOT_FOUND_TEXT,
    DEFAULT_DIALOG_PATH,
)
from faslr.core import get_startup_db_path

sample_db_path = DEFAULT_DIALOG_PATH + "/sample.db"


@pytest.fixture()
def new_db() -> str:
    """
    Reserve a database filename and clean up the file after the test.

    Yields
    ------
    str
        Filename reserved for the new database.
    """
    db_name = "unittest.db"
    yield db_name
    db_path = DEFAULT_DIALOG_PATH + "/" + db_name

    if os.path.isfile(db_path):
        os.remove(db_path)


@pytest.fixture()
def override_db() -> str:
    """
    Create a file for the database overwrite test and clean it up afterward.

    Yields
    ------
    str
        Name of the file created for the overwrite test.
    """
    db_name = "unittest.db"
    db_path = DEFAULT_DIALOG_PATH + "/" + db_name

    Path(db_path).touch()

    yield db_name

    if os.path.isfile(db_path):
        os.remove(db_path)


def test_connection_dialog_existing(qtbot: QtBot, setup_config: str) -> None:
    """
    Check that the connection dialog opens the sample database.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    setup_config : pathlib.Path
        Temporary application configuration file.
    """

    def handle_dialog() -> None:
        """Simulate keystrokes to type in the database name and press enter."""
        keyboard = Controller()

        dialog = QApplication.activeModalWidget()
        qtbot.addWidget(dialog)

        qtbot.waitUntil(callback=dialog.isVisible, timeout=5000)
        keyboard.type("sample.db")
        keyboard.press(Key.enter)
        keyboard.release(Key.enter)

    main_window = MainWindow()

    connection_dialog = ConnectionDialog(parent=main_window.menu_bar)

    # Set the radio button to indicate we want to connect to an existing database.
    connection_dialog.existing_connection.setChecked(True)

    QTimer.singleShot(500, handle_dialog)

    qtbot.mouseClick(
        connection_dialog.button_box.button(connection_dialog.ok_button),
        Qt.MouseButton.LeftButton,
        delay=1,
    )


def test_connection_dialog_new(qtbot: QtBot, new_db: str, setup_config: str) -> None:
    """
    Test whether the connection dialog can create a new database and connect to it.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    new_db : str
        Filename for the new test database.
    setup_config : pathlib.Path
        Temporary application configuration file.
    """
    db_name = new_db

    def handle_dialog():
        keyboard = Controller()

        dialog = QApplication.activeModalWidget()
        qtbot.addWidget(dialog)

        qtbot.waitUntil(callback=dialog.isVisible, timeout=5000)
        keyboard.type(db_name)
        keyboard.press(Key.enter)
        keyboard.release(Key.enter)

    connection_dialog = ConnectionDialog()

    connection_dialog.new_connection.setChecked(True)

    QTimer.singleShot(500, handle_dialog)

    qtbot.mouseClick(
        connection_dialog.button_box.button(connection_dialog.ok_button),
        Qt.MouseButton.LeftButton,
        delay=1,
    )


def test_connection_dialog_replace(
    qtbot: QtBot, override_db: pytest.fixture(), setup_config: str
) -> None:
    """
    Test replacing an existing database through the connection dialog.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    override_db : pytest.fixture()
        Name of the existing file to replace.
    setup_config : pathlib.Path
        Temporary application configuration file.
    """
    db_name = override_db

    def handle_override() -> None:
        """Simulate keystrokes to confirm replacing the existing file."""
        keyboard = Controller()

        dialog_override = QApplication.activeModalWidget()
        qtbot.addWidget(dialog_override)

        qtbot.waitUntil(callback=dialog_override.isVisible, timeout=5000)

        keyboard.press(Key.tab)
        keyboard.release(Key.tab)
        keyboard.press(Key.enter)
        keyboard.release(Key.enter)

    def handle_dialog():
        keyboard = Controller()

        dialog = QApplication.activeModalWidget()
        qtbot.addWidget(dialog)

        qtbot.waitUntil(callback=dialog.isVisible, timeout=5000)
        keyboard.type(db_name)
        keyboard.press(Key.enter)
        keyboard.release(Key.enter)

        QTimer.singleShot(500, handle_override)

    connection_dialog = ConnectionDialog()

    connection_dialog.new_connection.setChecked(True)

    QTimer.singleShot(500, handle_dialog)

    qtbot.mouseClick(
        connection_dialog.button_box.button(connection_dialog.ok_button),
        Qt.MouseButton.LeftButton,
        delay=1,
    )


def test_connection_dialog_cancel(qtbot: QtBot, setup_config: str) -> None:
    """
    Test whether pressing cancel on the connection dialog exits it.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    setup_config : pathlib.Path
        Temporary application configuration file.
    """
    connection_dialog = ConnectionDialog()
    qtbot.addWidget(connection_dialog)

    connection_dialog.reject()


def test_faslr_connection(
    sample_db: str,
    tmp_path: Path,
) -> None:
    """
    Verify both query interfaces use the requested file and release resources.

    Parameters
    ----------
    sample_db : str
        Private copy of the sample database.
    tmp_path : Path
        Directory for a missing database path.
    """
    with closing(FaslrConnection(sample_db)) as db:
        query = "SELECT file FROM pragma_database_list WHERE name = 'main'"
        assert db.connection.exec_driver_sql(query).scalar_one() == sample_db
        assert db.session.scalar(text(query)) == sample_db
        assert db.raw_connection.is_valid

    assert db.connection.closed
    assert not db.raw_connection.is_valid
    assert not db.session.in_transaction()

    missing = tmp_path / "missing.db"
    with pytest.raises(FileNotFoundError) as excinfo:
        FaslrConnection(str(missing))
    assert DB_NOT_FOUND_TEXT in str(excinfo.value)
    assert not missing.exists()


def test_connect_db() -> None:
    """Test function to connect to a database."""
    session_test, connection_test = connect_db(sample_db_path)

    assert isinstance(session_test, Session)
    assert isinstance(connection_test, Connection)

    session_test.close()

    with pytest.raises(FileNotFoundError) as excinfo:
        connect_db(db_path="blahblahblah.db")

    assert DB_NOT_FOUND_TEXT in str(excinfo.value)


def test_get_startup_db_path(setup_config: str) -> None:

    startup_db = get_startup_db_path(config_path=setup_config)

    assert startup_db == "None"
