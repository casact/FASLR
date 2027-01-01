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
    :return: str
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
    Make a copy of the sample db, so we do not alter the original.
    The tests will use this copy as the backend db.
    :return: The path to the copy of the sample db.
    """
    db_filename = DEFAULT_DIALOG_PATH + "/sample.db"
    test_db_filename = DEFAULT_DIALOG_PATH + "/sample_test.db"
    shutil.copy(db_filename, test_db_filename)
    yield test_db_filename

    os.remove(test_db_filename)
