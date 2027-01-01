"""
Install a Linux application menu entry for the current user's FASLR checkout.

Run ``.venv/bin/python packaging/install_desktop.py`` from the repository root.
The launcher runs ``python -m faslr`` in this checkout, so source changes take
effect the next time the application starts.
"""

import os
import subprocess
import sys
from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[1]


def launcher_path() -> Path:
    """
    Locate the development launcher for both installation and removal.

    Use the ``applications`` directory under ``XDG_DATA_HOME``, falling back to
    ``~/.local/share/applications`` when the variable is unset or empty.

    Returns
    -------
    Path
        Path to ``com.faslr.FASLR.Devel.desktop``.
    """
    data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    return data / "applications" / "com.faslr.FASLR.Devel.desktop"


def launcher_icon() -> str:
    """
    Select the initial launcher icon using GNOME's color preference.

    FASLR updates the icon at startup and when Qt reports a theme change.

    Returns
    -------
    str
        ``faslr-dark.svg`` when GNOME reports ``prefer-dark``, otherwise ``faslr.svg``.
        The default also applies if the query fails or times out.
    """
    # Check whether desktop prefers light or dark mode.
    try:
        scheme = subprocess.check_output(
            [
                "gsettings",
                "get",
                "org.gnome.desktop.interface",
                "color-scheme",
            ],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
    except OSError, subprocess.SubprocessError:
        return "faslr.svg"
    return "faslr-dark.svg" if scheme.strip() == "'prefer-dark'" else "faslr.svg"


def desktop_entry(python: str) -> str:
    """
    Build the desktop entry text for this checkout.

    Parameters
    ----------
    python : str
        Path to the Python interpreter. Pass the virtual environment's executable path
        without resolving symlinks or adding quotes.

    Returns
    -------
    str
        Complete desktop entry with the interpreter path escaped for the ``Exec`` field
        and the checkout root set as the working directory.
    """
    # The desktop entry parser unescapes backslashes before parsing Exec.
    python = python.replace("%", "%%")
    for char in ("\\", '"', "`", "$"):
        python = python.replace(char, "\\" + char)
    python = python.replace("\\", "\\\\")
    return dedent(f"""\
        [Desktop Entry]
        Type=Application
        Name=FASLR (Development)
        Comment=Free Actuarial System for Loss Reserving
        Exec="{python}" -m faslr
        Path={ROOT}
        Icon={ROOT / "faslr/style/icons" / launcher_icon()}
        StartupWMClass=FASLR-Dev
        Terminal=false
        Categories=Science;Math;
    """)


def install_launcher() -> None:
    """
    Create or update the current user's FASLR development launcher.

    Use the running interpreter if it belongs to a virtual environment.
    Otherwise, use ``.venv/bin/python`` in this checkout.

    Raises
    ------
    SystemExit
        If the fallback interpreter is unavailable or the development launcher path is a
        symlink.
    OSError
        If creating the directory or writing the launcher fails.
    """
    launcher = launcher_path()
    launcher.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    # Keep the venv path intact even if its Python is a symlink to system Python.
    python = sys.executable
    if sys.prefix == sys.base_prefix:
        python = str(ROOT / ".venv/bin/python")
        if not os.access(python, os.X_OK):
            raise SystemExit(
                "Run uv sync or run this script with your virtual environment's Python."
            )

    if launcher.is_symlink():
        raise SystemExit(f"Refusing to overwrite a symlink at {launcher}")
    launcher.write_text(
        data=desktop_entry(python),
        encoding="utf-8",
    )
    print(f"Installed {launcher}")


if __name__ == "__main__":
    install_launcher()
