"""Check that demo database selection protects existing files and connections."""

import sqlite3
import subprocess
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import pytest
from pytestqt.qtbot import QtBot

import faslr.database.core as core
from faslr.__main__ import MainWindow
from faslr.constants import SAMPLE_DB_NAME
from faslr.database.connection import ConnectionDialog
from faslr.demos import sample_db


@pytest.fixture()
def demo_database(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Path:
    """
    Isolate demo files and restore the process database settings after each test.

    Parameters
    ----------
    tmp_path : Path
        Temporary directory for the test.
    monkeypatch : pytest.MonkeyPatch
        Restores module attributes and the original working directory.

    Returns
    -------
    Path
        Destination for the generated database outside the working directory.
    """
    destination = tmp_path / "demo" / SAMPLE_DB_NAME
    destination.parent.mkdir()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sample_db, "SAMPLE_DB_DEFAULT_PATH", str(destination))
    monkeypatch.setattr(core, "db", "current.db")
    return destination


def test_generate_sample_db(
    demo_database: Path,
    qtbot: QtBot,
) -> None:
    """
    Verify that generation populates the demo database and preserves local files.

    Parameters
    ----------
    demo_database : Path
        Isolated destination for the real sample generator.
    qtbot : QtBot
        Manage the demo window during the test.
    """
    local_file = Path(SAMPLE_DB_NAME)
    local_file.write_bytes(b"unrelated data")

    sample_db.set_sample_db()

    assert core.db == str(demo_database)
    assert local_file.read_bytes() == b"unrelated data"
    window = MainWindow()
    qtbot.addWidget(window)
    assert window.project_model.rowCount() > 0
    assert window.menu_bar.new_action.isEnabled()
    with closing(sqlite3.connect(demo_database)) as database:
        assert (
            database.execute("SELECT COUNT(*) FROM project_view_data").fetchone()[0] > 0
        )


def test_reuse_sample_db(demo_database: Path) -> None:
    """
    Verify that selecting an existing database preserves its contents.

    Parameters
    ----------
    demo_database : Path
        Isolated destination for an existing database.
    """
    with closing(sqlite3.connect(demo_database)) as database:
        database.execute("CREATE TABLE custom_data (id INTEGER PRIMARY KEY)")
    original = demo_database.read_bytes()

    sample_db.set_sample_db()

    assert core.db == str(demo_database)
    assert demo_database.read_bytes() == original


def test_failed_sample_generation(
    demo_database: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Verify that a failed generator leaves no partial database or selection change.

    Parameters
    ----------
    demo_database : Path
        Isolated destination for the sample database.
    monkeypatch : pytest.MonkeyPatch
        Redirects generation to a script that exits after writing a partial file.
    """
    generator = Path("samples/db/generate_sample_db.py")
    generator.parent.mkdir(parents=True)
    generator.write_text(
        "from pathlib import Path\n"
        f"Path({SAMPLE_DB_NAME!r}).write_bytes(b'partial')\n"
        "raise SystemExit(3)\n"
    )
    monkeypatch.setattr(sample_db, "ROOT_PATH", str(Path.cwd()))

    with pytest.raises(subprocess.CalledProcessError) as error:
        sample_db.set_sample_db()

    assert error.value.returncode == 3
    assert core.db == "current.db"
    assert not list(demo_database.parent.iterdir())


def test_cancel_database_selection(
    demo_database: Path,
    qtbot: QtBot,
) -> None:
    """
    Keep the active sample database when the user cancels the file picker.

    Parameters
    ----------
    demo_database : Path
        Database selected before opening the connection dialog.
    qtbot : QtBot
        Manage the connection dialog during the test.
    """
    core.set_db(str(demo_database))
    dialog = ConnectionDialog()
    qtbot.addWidget(dialog)
    with patch.object(dialog.file_dialog, "getOpenFileName", return_value=("", "")):
        dialog.button_box.accepted.emit()

    assert core.db == str(demo_database)
