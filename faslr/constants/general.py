"""Define application metadata, resource locations and user paths."""

import os
from os.path import dirname
from pathlib import Path

from PyQt6.QtWidgets import QFileDialog

from faslr._version import __version__

BUILD_VERSION = __version__

# if "PYCHARM_HOSTED" in os.environ:
#     QT_FILEPATH_OPTION = QFileDialog.Option.DontUseNativeDialog
# # Don't cover this, can't test without leaving PyCharm.
# else:  # pragma no coverage
#     QT_FILEPATH_OPTION = QFileDialog.Option.ShowDirsOnly

QT_FILEPATH_OPTION = QFileDialog.Option.DontUseNativeDialog

# Path of the main faslr code moduels (e.g., FASLR/faslr)
ROOT_PATH = dirname(dirname(os.path.realpath(__file__)))

# Path of the FASLR main repo (e.g., FASLR)
REPO_PATH = dirname(ROOT_PATH)

# Identify editable checkouts by the source location, never by the working directory.
IS_DEVELOPMENT = (Path(REPO_PATH) / "pyproject.toml").is_file()
APPLICATION_NAME = "FASLR-Dev" if IS_DEVELOPMENT else "FASLR"
DISPLAY_NAME = "FASLR (Development)" if IS_DEVELOPMENT else "FASLR"
DESKTOP_FILE_NAME = "com.faslr.FASLR.Devel" if IS_DEVELOPMENT else "com.faslr.FASLR"


def _user_directory(
    variable: str,
    fallback: str,
) -> Path:
    """
    Resolve the FASLR directory for a user-specific XDG setting.

    Parameters
    ----------
    variable : str
        Environment variable containing the absolute base directory.
    fallback : str
        Directory relative to the user's home when the variable is unset,
        empty or relative.

    Returns
    -------
    pathlib.Path
        Base directory with ``faslr`` appended. No directory is created.
    """
    path = Path(os.environ.get(variable, ""))
    return (path if path.is_absolute() else Path.home() / fallback) / "faslr"


# Keep each checkout's existing settings and startup connection local to it.
if IS_DEVELOPMENT:
    CONFIG_PATH = os.path.join(ROOT_PATH, "faslr.ini")
    LOG_PATH = os.path.join(ROOT_PATH, "faslr.log")
    DEFAULT_DIALOG_PATH = REPO_PATH
else:
    CONFIG_PATH = str(_user_directory("XDG_CONFIG_HOME", ".config") / "faslr.ini")
    LOG_PATH = str(_user_directory("XDG_STATE_HOME", ".local/state") / "faslr.log")
    DEFAULT_DIALOG_PATH = str(Path.home())

# Path for template files, i.e., the generic configuration file
TEMPLATES_PATH = os.path.join(dirname(dirname(os.path.realpath(__file__))), "templates")

CONFIG_TEMPLATES_PATH = os.path.join(TEMPLATES_PATH, "config_template.ini")

SAMPLE_DIALOG_PATH = dirname(ROOT_PATH) + "/faslr/samples/"

# Path for icons
ICONS_PATH = os.path.join(dirname(dirname(os.path.realpath(__file__))), "style/icons/")

# URL of the documentation website
DOCUMENTATION_URL = "https://faslr.com"

GITHUB_URL = "https://github.com/casact/faslr"

DISCUSSIONS_URL = "https://github.com/casact/FASLR/discussions"

ISSUES_URL = "https://github.com/casact/FASLR/issues"

OCTICONS_PATH = os.path.join(
    dirname(dirname(os.path.realpath(__file__))), "style/icons/octicons/"
)


# Installed copies and source archives have no checkout metadata.
CURRENT_BRANCH = BRANCH_SHA = CURRENT_COMMIT_LONG = CURRENT_COMMIT = ""
if IS_DEVELOPMENT and (Path(REPO_PATH) / ".git").exists():
    import git

    repo = git.Repo(REPO_PATH)
    CURRENT_COMMIT_LONG = repo.head.commit.hexsha
    CURRENT_COMMIT = repo.git.rev_parse(CURRENT_COMMIT_LONG, short=6)
    if repo.head.is_detached:
        CURRENT_BRANCH = "Detached HEAD"
    else:
        CURRENT_BRANCH = repo.active_branch.name
        BRANCH_SHA = CURRENT_COMMIT

SAMPLE_DB_NAME = "sample.db"
SAMPLE_DB_DEFAULT_PATH = os.path.join(DEFAULT_DIALOG_PATH, SAMPLE_DB_NAME)
