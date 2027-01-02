"""Check the main window's analysis tab controls."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QTabBar
from pytestqt.qtbot import QtBot

from faslr.__main__ import MainWindow


def test_close_moved_tab(qtbot: QtBot) -> None:
    """
    Check both close button themes and close a tab after moving it.

    Parameters
    ----------
    qtbot : QtBot
        Manage the window and simulate clicking the close button.
    """
    window = MainWindow()
    qtbot.addWidget(window)
    # Avoid native mouse-enter events while the test controls hover state.
    window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    window.show()
    tabs = window.analysis_pane
    bar = tabs.tabBar()
    bar.moveTab(0, 1)
    button = bar.tabButton(1, QTabBar.ButtonPosition.RightSide)
    if button is None:
        button = bar.tabButton(1, QTabBar.ButtonPosition.LeftSide)
    assert button is not None

    for scheme, stroke, hover in (
        (Qt.ColorScheme.Light, "#646971", "#e3e5e9"),
        (Qt.ColorScheme.Dark, "#cbced4", "#606369"),
    ):
        window.apply_color_scheme(scheme)
        button.setAttribute(Qt.WidgetAttribute.WA_UnderMouse, False)
        idle = button.grab().toImage()
        assert idle.pixelColor(idle.rect().center()).name() == stroke
        assert idle.pixelColor(idle.width() // 2, 2).name() != hover

        button.setAttribute(Qt.WidgetAttribute.WA_UnderMouse, True)
        image = button.grab().toImage()
        assert image.pixelColor(image.rect().center()).name() == stroke
        assert image.pixelColor(image.width() // 2, 2).name() == hover

    qtbot.mouseClick(button, Qt.MouseButton.LeftButton)
    assert tabs.count() == 1
    assert tabs.widget(0) is window.xyz_tab
