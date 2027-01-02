"""Provide private copies of FASLR configuration and sample data for each test."""

from collections.abc import Iterator
from pathlib import Path
from shutil import copyfile

import pytest

import faslr.database.core as core
from faslr.constants import (
    CONFIG_TEMPLATES_PATH,
    SAMPLE_DB_DEFAULT_PATH,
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
    monkeypatch.setattr(core, "database", None)
    monkeypatch.setattr(core, "db", None)
    monkeypatch.setattr(core, "connection_established", False)


@pytest.fixture()
def setup_config(tmp_path: Path) -> Iterator[Path]:
    """
    Copy the configuration template and remove the copy after the test.

    Parameters
    ----------
    tmp_path : Path
        Directory reserved for this test by pytest.

    Yields
    ------
    Path
        Writable copy of the configuration template.

    Raises
    ------
    FileNotFoundError
        If the configuration template is missing.
    """
    config = tmp_path / "faslr_test.ini"
    copyfile(CONFIG_TEMPLATES_PATH, config)
    try:
        yield config
    finally:
        config.unlink(missing_ok=True)


@pytest.fixture()
def sample_db(tmp_path: Path) -> Iterator[str]:
    """
    Copy the sample database and remove the copy after the test.

    Parameters
    ----------
    tmp_path : Path
        Directory reserved for this test by pytest.

    Yields
    ------
    str
        Path to a private SQLite database that the test can modify.

    Raises
    ------
    FileNotFoundError
        If the sample database has not been generated.
    """
    database = tmp_path / "sample_test.db"
    copyfile(SAMPLE_DB_DEFAULT_PATH, database)
    try:
        yield str(database)
    finally:
        database.unlink(missing_ok=True)
