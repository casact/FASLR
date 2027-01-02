"""Check test file isolation for configuration and sample databases."""

import sqlite3
from contextlib import closing
from pathlib import Path

from faslr.constants import (
    CONFIG_TEMPLATES_PATH,
    SAMPLE_DB_DEFAULT_PATH,
)


def test_config_copy(
    setup_config: Path,
    tmp_path: Path,
) -> None:
    """
    Verify that editing the test configuration leaves the template intact.

    Parameters
    ----------
    setup_config : Path
        Copy of the configuration template.
    tmp_path : Path
        Directory reserved for the current test.
    """
    template = Path(CONFIG_TEMPLATES_PATH)
    original = template.read_bytes()
    assert setup_config.parent == tmp_path
    assert setup_config.read_bytes() == original

    setup_config.write_text("[test]\n")
    assert template.read_bytes() == original
    setup_config.unlink()  # Teardown also accepts a file removed by the test.


def test_database_copy(
    sample_db: str,
    tmp_path: Path,
) -> None:
    """
    Verify that a committed schema change affects only this test's database.

    Parameters
    ----------
    sample_db : str
        Path to the working copy of the sample database.
    tmp_path : Path
        Directory reserved for the current test.
    """
    source = Path(SAMPLE_DB_DEFAULT_PATH)
    original = source.read_bytes()
    database = Path(sample_db)
    assert database.parent == tmp_path
    assert database.read_bytes() == original

    with closing(sqlite3.connect(sample_db)) as connection:
        connection.execute("CREATE TABLE fixture_probe (id INTEGER PRIMARY KEY)")
        connection.commit()
    assert database.read_bytes() != original
    assert source.read_bytes() == original
