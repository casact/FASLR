from contextlib import closing
from pathlib import Path
from unittest.mock import (
    Mock,
    patch,
)

import pytest
from pynput.keyboard import (
    Controller,
    Key,
)
from PyQt6.QtCore import (
    Qt,
    QTimer,
)
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QMessageBox,
)
from pytestqt.qtbot import QtBot
from sqlalchemy import text
from sqlalchemy.event import listen

import faslr.database.core as core
from faslr.__main__ import MainWindow
from faslr.constants import DB_NOT_FOUND_TEXT
from faslr.database.connection import (
    ConnectionDialog,
    FaslrConnection,
    populate_project_tree,
)
from faslr.index import FIndex
from faslr.project.manager import ProjectManager


@pytest.fixture()
def new_db(tmp_path: Path) -> Path:
    """
    Reserve a private destination without creating the database.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Directory isolated to this test by pytest.

    Returns
    -------
    pathlib.Path
        Destination for the database save dialog.
    """
    return tmp_path / "unittest.db"


@pytest.fixture()
def override_db(new_db: Path) -> str:
    """
    Prepare an existing file for the overwrite dialog.

    Parameters
    ----------
    new_db : pathlib.Path
        Private destination supplied by the new database fixture.

    Returns
    -------
    str
        Absolute filename to enter in the save dialog.
    """
    new_db.write_text("Original contents", encoding="utf-8")
    return str(new_db)


def test_connection_dialog_existing(
    qtbot: QtBot,
    sample_db: str,
) -> None:
    """
    Retry a failed open and load the sample project through the OK button.

    Parameters
    ----------
    qtbot : QtBot
        Manage the window and its dialog.
    sample_db : str
        Private copy of the sample database.
    """
    window = MainWindow()
    qtbot.addWidget(window)
    dialog = ConnectionDialog(window.menu_bar)
    dialog.show()
    assert dialog.existing_connection.isChecked()
    ok = dialog.button_box.button(dialog.ok_button)
    assert ok is not None

    with (
        patch.object(dialog.file_dialog, "getOpenFileName") as picker,
        patch.object(QMessageBox, "warning") as warning,
    ):
        picker.return_value = (sample_db + ".missing", "")
        ok.click()
        warning.assert_called_once()
        assert dialog.isVisible()
        assert core.db is None
        assert window.project_model.rowCount() == 0

        picker.return_value = (sample_db, "")
        ok.click()
    warning.assert_called_once()
    assert dialog.result() == QDialog.DialogCode.Accepted
    assert not dialog.isVisible()
    assert core.db == window.db == sample_db
    assert window.menu_bar.new_action.isEnabled()
    assert window.project_model.findItems("USA")


def test_connection_dialog_new(
    qtbot: QtBot,
    new_db: Path,
) -> None:
    """
    Cancel a save, then create a database and reopen a saved segment.

    Parameters
    ----------
    qtbot : QtBot
        Manage the connection dialog.
    new_db : pathlib.Path
        Destination for the new database.
    """
    dialog = ConnectionDialog()
    qtbot.addWidget(dialog)
    dialog.new_connection.setChecked(True)
    dialog.show()
    ok = dialog.button_box.button(dialog.ok_button)
    assert ok is not None

    with (
        patch.object(QFileDialog, "getSaveFileName") as picker,
        patch.object(QMessageBox, "warning") as warning,
    ):
        picker.return_value = ("", "")
        ok.click()
        assert dialog.isVisible()
        assert not new_db.exists()
        assert core.db is None

        picker.return_value = (str(new_db), "")
        ok.click()
    warning.assert_not_called()
    assert dialog.result() == QDialog.DialogCode.Accepted
    assert core.db == str(new_db)
    assert new_db.is_file()

    project = ProjectManager(new_db)
    with closing(project.database):
        assert project.contents() == ([], [])
        segment_id = project.save("segment", "Auto")

    reopened = ProjectManager(new_db)
    with closing(reopened.database):
        _, segments = reopened.contents()
        saved = [(row.segment_id, row.name) for row in segments]
        assert saved == [(segment_id, "Auto")]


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


def test_connection_dialog_cancel(
    qtbot: QtBot,
    sample_db: str,
) -> None:
    """
    Keep the current project open when cancelling the picker or the dialog.

    Parameters
    ----------
    qtbot : QtBot
        Manage the window and its dialog.
    sample_db : str
        Database already open when the dialog appears.
    """
    window = MainWindow()
    qtbot.addWidget(window)
    populate_project_tree(sample_db, window)
    active = core.database
    assert active is not None
    dialog = ConnectionDialog(window.menu_bar)
    dialog.show()
    ok = dialog.button_box.button(dialog.ok_button)
    cancel = dialog.button_box.button(dialog.cancel_button)
    assert ok is not None and cancel is not None

    with patch.object(dialog.file_dialog, "getOpenFileName", return_value=("", "")):
        ok.click()
    assert dialog.isVisible()
    assert core.database is active

    with qtbot.waitSignal(dialog.rejected, timeout=1000):
        cancel.click()
    assert dialog.result() == QDialog.DialogCode.Rejected
    assert not dialog.isVisible()
    assert core.database is active
    assert window.db == sample_db


def test_faslr_connection(
    sample_db: str,
    tmp_path: Path,
) -> None:
    """
    Verify the session uses the requested file and releases its connection.

    Parameters
    ----------
    sample_db : str
        Private copy of the sample database.
    tmp_path : Path
        Directory for a missing database path.
    """
    with closing(FaslrConnection(sample_db)) as db:
        query = "SELECT file FROM pragma_database_list WHERE name = 'main'"
        pool = db.engine.pool
        assert db.session.scalar(text(query)) == sample_db
        connection = db.session.connection()

    assert connection.closed
    assert db.engine.pool is not pool
    assert not db.session.in_transaction()

    missing = tmp_path / "missing.db"
    with pytest.raises(FileNotFoundError) as excinfo:
        FaslrConnection(str(missing))
    assert DB_NOT_FOUND_TEXT in str(excinfo.value)
    assert not missing.exists()


def test_database_selection(
    sample_db: str,
    qtbot: QtBot,
) -> None:
    """
    Verify index reads share the project engine until the window closes.

    Parameters
    ----------
    sample_db : str
        Private project database with sample indices.
    qtbot : QtBot
        Manage the main window during the test.
    """
    window = MainWindow()
    qtbot.addWidget(window)
    populate_project_tree(sample_db, window)
    project = window.project_model.manager
    assert project is not None
    assert core.db == sample_db
    returned = Mock()
    listen(project.engine, "checkin", returned)
    FIndex(from_id=1)
    returned.assert_called_once()

    window.close()
    assert core.db is None and core.database is None
    with pytest.raises(FileNotFoundError):
        FIndex(from_id=1)
