import configparser
import os

from faslr.constants import CONFIG_PATH


def get_startup_db_path(config_path: str = CONFIG_PATH) -> str:
    """
    Read the startup database path from the configuration file.

    Parameters
    ----------
    config_path : str, optional
        Path to the configuration file containing the startup settings.

    Returns
    -------
    str
        Database path stored in the startup connection settings.
    """
    config = configparser.ConfigParser()
    config.read(config_path)
    config.sections()
    startup_db = config["STARTUP_CONNECTION"]["startup_db"]

    return startup_db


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
