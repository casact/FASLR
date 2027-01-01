"""Test FASLR's application, window, and system tray icons."""

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QSystemTrayIcon,
)

from faslr.__main__ import MainWindow


def test_window_icon_without_tray(
    qtbot,
    monkeypatch,
):
    """
    Verify that the window icon renders when the system tray is unavailable.

    Check that the red square and transparent lower-right corner survive
    scaling to several common icon sizes.

    Parameters
    ----------
    qtbot : QtBot
        Qt fixture that manages the main window's lifetime.
    monkeypatch : pytest.MonkeyPatch
        Pytest fixture used to simulate an unavailable tray.
    """
    monkeypatch.setattr(QSystemTrayIcon, "isSystemTrayAvailable", lambda: False)
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.tray_icon is None
    for size in (16, 22, 32, 64):
        image = window.windowIcon().pixmap(size, size).toImage()
        assert not image.isNull()
        width = image.width()
        assert image.pixelColor(width // 5, width // 5).name() == "#ed291c"
        assert image.pixelColor(width - 1, width - 1).alpha() == 0


class TestTrayIcon:
    """Test the main window with a system tray available."""

    @pytest.fixture(autouse=True)
    def setup_tray(
        self,
        qtbot,
        monkeypatch,
    ):
        """
        Create a fresh window and tray icon for each scenario.

        Parameters
        ----------
        qtbot : QtBot
            Qt test fixture for widget interaction and cleanup.
        monkeypatch : pytest.MonkeyPatch
            Pytest fixture that restores changes to the test environment.
        """
        monkeypatch.setattr(QSystemTrayIcon, "isSystemTrayAvailable", lambda: True)
        self.window = MainWindow()
        qtbot.addWidget(self.window)
        self.tray = self.window.tray_icon

    def test_initial_icon(self):
        """The tray starts visible with the main window's icon."""
        assert self.tray.isVisible()
        assert self.tray.icon().cacheKey() == self.window.windowIcon().cacheKey()

    @pytest.mark.parametrize(
        "scheme, tip",
        [
            pytest.param(Qt.ColorScheme.Dark, "#ffffff", id="dark"),
            pytest.param(Qt.ColorScheme.Light, "#111111", id="light"),
        ],
    )
    def test_icon_colors(self, scheme, tip):
        """
        Check the tip color and transparency of all three icons.

        Parameters
        ----------
        scheme : Qt.ColorScheme
            Color scheme to apply.
        tip : str
            Expected hexadecimal color of the triangle tip.
        """
        self.window.apply_color_scheme(scheme)
        for icon in (
            QApplication.windowIcon(),
            self.window.windowIcon(),
            self.tray.icon(),
        ):
            image = icon.pixmap(136, 136).toImage()
            assert image.pixelColor(77, 46).name() == tip
            assert image.pixelColor(77, 20).name() == "#ffce09"
            assert image.pixelColor(68, 20).alpha() == 0

    def test_context_menu_keeps_window_minimized(self):
        """Opening the context menu leaves the window minimized."""
        self.window.showMinimized()
        self.tray.activated.emit(QSystemTrayIcon.ActivationReason.Context)
        assert self.window.isMinimized()

    @pytest.mark.parametrize(
        "reason",
        [
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ],
    )
    def test_activation_restores_window(self, reason):
        """
        Clicking or double-clicking the tray icon restores the window.

        Parameters
        ----------
        reason : QSystemTrayIcon.ActivationReason
            Tray activation event to simulate.
        """
        self.window.showMinimized()
        self.tray.activated.emit(reason)
        assert self.window.isVisible()
        assert not self.window.isMinimized()

    def test_show_action(self):
        """Choosing Show restores the minimized window."""
        self.window.showMinimized()
        show, _ = self.tray.contextMenu().actions()
        show.trigger()
        assert self.window.isVisible()
        assert not self.window.isMinimized()

    def test_quit_action(self):
        """Choosing Quit closes the window and hides the tray icon."""
        self.window.show()
        _, quit_action = self.tray.contextMenu().actions()
        quit_action.trigger()
        assert not self.window.isVisible()
        assert not self.tray.isVisible()
