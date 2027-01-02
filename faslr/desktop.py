"""Keep the development launcher's icon in sync with the running application."""

import logging
from pathlib import Path

from PyQt6.QtCore import (
    QIODevice,
    QSaveFile,
    QStandardPaths,
)

from faslr.constants.general import (
    APPLICATION_NAME,
    DESKTOP_FILE_NAME,
    ICONS_PATH,
    IS_DEVELOPMENT,
    REPO_PATH,
)


def sync_launcher_icon(icon_name: str) -> None:
    """
    Update the icon of this checkout's existing development launcher.

    Preserve custom icons and other desktop entry fields. A missing or
    unwritable launcher must never prevent the application from starting.

    Parameters
    ----------
    icon_name : str
        Filename of the icon used by the window and tray.
    """
    if not IS_DEVELOPMENT:
        return

    data = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.GenericDataLocation
    )
    launcher = Path(data) / "applications" / f"{DESKTOP_FILE_NAME}.desktop"
    if launcher.is_symlink() or not launcher.is_file():
        return

    try:
        entry = launcher.read_text(encoding="utf-8", newline="")
    except OSError, UnicodeError:
        logging.warning("Could not read %s", launcher, exc_info=True)
        return

    lines = entry.splitlines()
    if (
        f"Path={REPO_PATH}" not in lines
        or f"StartupWMClass={APPLICATION_NAME}" not in lines
    ):
        return

    icons = Path(ICONS_PATH)
    old = next((line for line in lines if line.startswith("Icon=")), None)
    new = f"Icon={icons / icon_name}"
    if old == new or old not in (
        f"Icon={icons / 'faslr.svg'}",
        f"Icon={icons / 'faslr-dark.svg'}",
    ):
        return

    # Replace the file atomically so the desktop never reads a partial entry.
    updated = entry.replace(f"\n{old}", f"\n{new}", 1).encode("utf-8")
    output = QSaveFile(str(launcher))
    if (
        not output.open(QIODevice.OpenModeFlag.WriteOnly)
        or output.write(updated) != len(updated)
        or not output.commit()
    ):
        logging.warning("Could not update %s: %s", launcher, output.errorString())
