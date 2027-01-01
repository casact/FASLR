"""The checkout launcher and a packaged FASLR can coexist."""

import runpy
import shutil
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import Qt

from faslr.__main__ import MainWindow
from faslr.constants import general
from faslr.desktop import sync_launcher_icon
from faslr.style.main import MAIN_WINDOW_TITLE

ROOT = Path(general.REPO_PATH)


def test_development_launcher(tmp_path, monkeypatch):
    """
    Verify the development launcher's identity, icon, and checkout paths.

    Use a virtual environment path containing spaces to check that the
    launcher quotes the interpreter correctly.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for this test.
    monkeypatch : pytest.MonkeyPatch
        Pytest fixture that restores changes to the test environment.
    """
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setattr(sys, "prefix", str(tmp_path / "venv"))
    python = tmp_path / "venv with spaces" / "bin" / "python"
    monkeypatch.setattr(sys, "executable", str(python))
    installer = runpy.run_path(str(ROOT / "packaging" / "install_desktop.py"))
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **kw: "'prefer-dark'\n")
    apps = tmp_path / "applications"
    installer["install_launcher"]()

    assert general.DESKTOP_FILE_NAME == "com.faslr.FASLR.Devel"
    launcher = apps / f"{general.DESKTOP_FILE_NAME}.desktop"
    entry = launcher.read_text()
    assert f"Name={general.DISPLAY_NAME}\n" in entry
    assert f"StartupWMClass={general.APPLICATION_NAME}\n" in entry
    assert f'Exec="{python}" -m faslr\n' in entry
    assert f"Path={ROOT}\n" in entry
    assert f"Icon={ROOT}/faslr/style/icons/faslr-dark.svg\n" in entry
    assert general.DISPLAY_NAME in MAIN_WINDOW_TITLE
    assert Path(general.CONFIG_PATH).parent == ROOT / "faslr"
    assert Path(general.LOG_PATH).parent == ROOT / "faslr"


def test_launcher_follows_color_scheme(tmp_path, monkeypatch, qtbot, qapp):
    """
    Verify that the launcher icon follows Qt's theme at startup and during use.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for this test.
    monkeypatch : pytest.MonkeyPatch
        Pytest fixture that restores changes to the test environment.
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    qapp : QApplication
        Application instance for the test.
    """
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    installer = runpy.run_path(str(ROOT / "packaging" / "install_desktop.py"))
    hints = qapp.styleHints()
    dark = hints.colorScheme() == Qt.ColorScheme.Dark
    # Start with the opposite icon to simulate a theme change while closed.
    scheme = "'default'" if dark else "'prefer-dark'"
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **kw: scheme)
    installer["install_launcher"]()
    launcher = installer["launcher_path"]()
    original = launcher.read_text()
    light_entry = original.replace("faslr-dark.svg", "faslr.svg")
    dark_entry = light_entry.replace("faslr.svg", "faslr-dark.svg")

    window = MainWindow(application=qapp)
    qtbot.addWidget(window)
    assert launcher.read_text() == (dark_entry if dark else light_entry)

    hints.colorSchemeChanged.emit(Qt.ColorScheme.Dark)
    assert launcher.read_text() == dark_entry
    hints.colorSchemeChanged.emit(Qt.ColorScheme.Light)
    assert launcher.read_text() == light_entry
    hints.colorSchemeChanged.emit(hints.colorScheme())


def test_launcher_sync_respects_local_changes(tmp_path, monkeypatch):
    """
    Verify that icon updates respect local changes and missing launchers.

    Check custom icons, launchers for other checkouts and symbolic links.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for this test.
    monkeypatch : pytest.MonkeyPatch
        Pytest fixture that restores changes to the test environment.
    """
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    installer = runpy.run_path(str(ROOT / "packaging" / "install_desktop.py"))
    launcher = installer["launcher_path"]()
    sync_launcher_icon("faslr-dark.svg")
    assert not launcher.exists()

    monkeypatch.setattr(subprocess, "check_output", lambda *a, **kw: "'default'")
    installer["install_launcher"]()
    entry = launcher.read_text()
    for modified in (
        entry.replace(f"Path={ROOT}", "Path=/another/checkout"),
        entry.replace("faslr.svg", "custom.svg"),
    ):
        launcher.write_text(modified)
        sync_launcher_icon("faslr-dark.svg")
        assert launcher.read_text() == modified

    launcher.write_text(entry)
    target = launcher.rename(tmp_path / "other.desktop")
    launcher.symlink_to(target)
    sync_launcher_icon("faslr-dark.svg")
    assert launcher.is_symlink()
    assert target.read_text() == entry


def test_uninstall_development_launcher(tmp_path, monkeypatch):
    """
    Verify that repeated uninstalls remove only the development launcher.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for this test.
    monkeypatch : pytest.MonkeyPatch
        Pytest fixture that restores changes to the test environment.
    """
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    apps = tmp_path / "applications"
    apps.mkdir()
    system = apps / "com.faslr.FASLR.desktop"
    system.write_text("system launcher")
    launcher = apps / "com.faslr.FASLR.Devel.desktop"
    install = ROOT / "packaging/install_desktop.py"
    uninstall = ROOT / "packaging/uninstall_desktop.py"

    subprocess.run((sys.executable, install), check=True)
    assert launcher.is_file()
    for _ in range(2):
        subprocess.run((sys.executable, uninstall), check=True, cwd=tmp_path)
        assert not launcher.exists()
        assert system.read_text() == "system launcher"


def test_uninstall_protects_other_launchers(tmp_path, monkeypatch):
    """
    Verify that the uninstaller rejects symlinks and launchers for other checkouts.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for this test.
    monkeypatch : pytest.MonkeyPatch
        Pytest fixture that restores changes to the test environment.
    """
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    launcher = tmp_path / ".local/share/applications/com.faslr.FASLR.Devel.desktop"
    launcher.parent.mkdir(parents=True)
    command = (sys.executable, ROOT / "packaging/uninstall_desktop.py")
    other = "[Desktop Entry]\nPath=/another/checkout\nStartupWMClass=FASLR-Dev\n"
    launcher.write_text(other)
    assert subprocess.run(command).returncode != 0
    assert launcher.read_text() == other

    target = launcher.rename(tmp_path / "other.desktop")
    launcher.symlink_to(target)
    assert subprocess.run(command).returncode != 0
    assert launcher.is_symlink()
    assert target.read_text() == other


def test_installed_paths_ignore_current_checkout(tmp_path, monkeypatch):
    """
    Simulate launching an installed copy from inside a development checkout.

    Verify that it uses the system application identity and XDG settings
    and log paths without picking up the checkout's Git commit.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for this test.
    monkeypatch : pytest.MonkeyPatch
        Pytest fixture that restores changes to the test environment.
    """
    monkeypatch.chdir(ROOT)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    module = tmp_path / "site-packages/faslr/constants/general.py"
    module.parent.mkdir(parents=True)
    shutil.copyfile(general.__file__, module)
    installed = runpy.run_path(str(module))

    assert installed["DESKTOP_FILE_NAME"] == "com.faslr.FASLR"
    assert installed["APPLICATION_NAME"] == "FASLR"
    assert Path(installed["CONFIG_PATH"]) == tmp_path / "config/faslr/faslr.ini"
    assert Path(installed["LOG_PATH"]) == tmp_path / "state/faslr/faslr.log"
    assert not installed["CURRENT_COMMIT"]
