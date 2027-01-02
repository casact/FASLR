"""Check startup preferences without opening a database or a file dialog."""

from configparser import MissingSectionHeaderError
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

import pytest

import faslr.database.core as core
from faslr.constants import general
from faslr.database.core import get_startup_db_path


def test_user_directory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Accept only absolute XDG paths and leave the filesystem unchanged.

    Parameters
    ----------
    tmp_path : Path
        Temporary home directory.
    monkeypatch : pytest.MonkeyPatch
        Restore the original environment after each case.
    """
    monkeypatch.setenv("HOME", str(tmp_path))
    state = tmp_path / "custom state"
    monkeypatch.setenv("XDG_STATE_HOME", str(state))
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)

    # Simulate an installation without changing the running app's constants.
    with patch.object(Path, "is_file", return_value=False):
        paths = run_path(general.__file__)
        assert paths["LOG_PATH"] == str(state / "faslr/faslr.log")
        default = str(tmp_path / ".config/faslr/faslr.ini")
        assert paths["CONFIG_PATH"] == default
        for invalid in ("", "relative/path"):
            monkeypatch.setenv("XDG_CONFIG_HOME", invalid)
            assert run_path(general.__file__)["CONFIG_PATH"] == default

    assert not state.exists()
    assert not (tmp_path / ".config").exists()


def test_get_startup_db_path(setup_config: Path) -> None:
    """
    Read default, saved and empty preferences from a private configuration.

    Parameters
    ----------
    setup_config : Path
        Writable copy of the FASLR configuration template.
    """
    assert get_startup_db_path(setup_config) == "None"

    database = setup_config.parent / "Reserve studies.db"
    setup_config.write_text(f"[STARTUP_CONNECTION]\nstartup_db = {database}\n")
    assert get_startup_db_path(str(setup_config)) == str(database)
    with patch("faslr.constants.CONFIG_PATH", str(setup_config)):
        assert run_path(core.__file__)["db"] == str(database)
    assert not database.exists()

    setup_config.write_text("[STARTUP_CONNECTION]\nstartup_db =\n")
    assert get_startup_db_path(setup_config) == ""
    with patch("faslr.constants.CONFIG_PATH", str(setup_config)):
        assert run_path(core.__file__)["db"] is None


def test_invalid_startup_config(tmp_path: Path) -> None:
    """
    Distinguish missing settings from a malformed configuration file.

    Parameters
    ----------
    tmp_path : Path
        Temporary directory for the missing and invalid files.
    """
    config = tmp_path / "faslr.ini"
    with pytest.raises(KeyError, match="STARTUP_CONNECTION"):
        get_startup_db_path(config)
    config.write_text("[STARTUP_CONNECTION]\n")
    with pytest.raises(KeyError, match="startup_db"):
        get_startup_db_path(config)
    config.write_text("startup_db = sample.db\n")
    with pytest.raises(MissingSectionHeaderError):
        get_startup_db_path(config)
