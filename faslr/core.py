"""Track the active database and read the saved startup preference."""

import configparser
import os
from pathlib import Path

from faslr.constants import CONFIG_PATH


def get_startup_db_path(config_path: str | Path = CONFIG_PATH) -> str:
    """
    Read the startup database path from the configuration file.

    Parameters
    ----------
    config_path : str or pathlib.Path, optional
        INI file to read. Defaults to the application configuration file.

    Returns
    -------
    str
        Saved path without checking whether the database exists. The default
        template stores the string ``"None"``. At startup, FASLR treats that
        value and an empty string as no selection.

    Raises
    ------
    KeyError
        If the file cannot be read or lacks the startup section or option.
    configparser.Error
        If the INI syntax or value interpolation is invalid.
    """
    config = configparser.ConfigParser()
    config.read(config_path)
    return config["STARTUP_CONNECTION"]["startup_db"]


config_path: str = CONFIG_PATH

# Flag to determine whether there is an active database connection. Most project-related functions
# should be disabled unless a connection is established.
connection_established = False

# The startup preference initializes the active path once. Demos and the
# connection dialog can then select a different database for this process.
db: str | None = None
if os.path.isfile(config_path):
    db = get_startup_db_path(config_path=config_path)
    if db in ("", "None"):
        db = None


def set_db(path: str | None) -> None:
    """
    Select the database path for the current process.

    Parameters
    ----------
    path : str or None
        Database path to remember, or None to clear the selection.

    Notes
    -----
    This only updates ``core.db``. It does not open the file, change the
    connection status or write the startup preference.
    """
    global db
    db = path
