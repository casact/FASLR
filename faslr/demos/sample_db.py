"""Select the sample database for standalone FASLR demos."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import faslr.core as core
from faslr.constants import (
    ROOT_PATH,
    SAMPLE_DB_DEFAULT_PATH,
    SAMPLE_DB_NAME,
)


def set_sample_db() -> None:
    """
    Select the sample database for this process without changing saved settings.

    Reuse the existing sample file or generate it in a temporary directory.
    The active database and sample flag change only after the file is ready.

    Raises
    ------
    subprocess.CalledProcessError
        If the sample database generator exits unsuccessfully.
    OSError
        If the generator cannot start or the sample file cannot be installed.
    """
    database = Path(SAMPLE_DB_DEFAULT_PATH)
    if not database.is_file():
        generator = Path(ROOT_PATH) / "samples" / "db" / "generate_sample_db.py"
        # The generator replaces sample.db in its working directory.
        with TemporaryDirectory(dir=database.parent) as work:
            subprocess.run(
                [
                    sys.executable,
                    str(generator),
                ],
                cwd=work,
                check=True,
            )
            (Path(work) / SAMPLE_DB_NAME).replace(database)

    core.set_db(SAMPLE_DB_DEFAULT_PATH)
    core.use_sample = True
