import os
import shutil
from pathlib import Path

import pytest

import faslr.core as core
from faslr.constants import (
    CONFIG_TEMPLATES_PATH,
    DEFAULT_DIALOG_PATH,
)


@pytest.fixture(autouse=True)
def isolate_database_selection(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Keep database selections local to each test.

    Parameters
    ----------
    monkeypatch : pytest.MonkeyPatch
        Restore the active database and connection state after the test.
    """
    monkeypatch.setattr(core, "db", None)
    monkeypatch.setattr(core, "connection_established", False)


@pytest.fixture()
def setup_config(tmp_path: Path) -> str:
    """
    Use a temporary config file for the test.

    Parameters
    ----------
    tmp_path : Path
        Temporary directory for this test.

    Yields
    ------
    pathlib.Path
        Path to the temporary configuration file.

    Raises
    ------
    FileNotFoundError
        If the configuration template is missing.
    """
    if os.path.isfile(CONFIG_TEMPLATES_PATH):
        dest_path = tmp_path / "faslr_test.ini"
        shutil.copy(CONFIG_TEMPLATES_PATH, dest_path)
    else:
        raise FileNotFoundError("CONFIG_PATH does not point to a valid config file.")

    yield dest_path

    # Teardown - delete test config file

    if os.path.isfile(dest_path):
        os.remove(dest_path)


@pytest.fixture()
def sample_db() -> str:
    """
    Copy the sample database so tests leave the original untouched.

    Yields
    ------
    str
        Path to the working copy of the sample database.
    """
    db_filename = DEFAULT_DIALOG_PATH + "/sample.db"
    test_db_filename = DEFAULT_DIALOG_PATH + "/sample_test.db"
    shutil.copy(db_filename, test_db_filename)
    yield test_db_filename

    os.remove(test_db_filename)
