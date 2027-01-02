from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

from faslr.constants.general import (
    DISPLAY_NAME,
    ICONS_PATH,
)

MAIN_WINDOW_WIDTH = 2500
MAIN_WINDOW_HEIGHT = 900

MAIN_WINDOW_TITLE = f"{DISPLAY_NAME} - Free Actuarial System for Loss Reserving"

MAIN_WINDOW_BACKGROUND_COLOR_LIGHT = QColor.fromRgb(245, 245, 245)
MAIN_WINDOW_BACKGROUND_COLOR_DARK = QColor.fromRgb(42, 42, 42)


def qss_tab_close_button(scheme: Qt.ColorScheme) -> str:
    """
    Build the stylesheet for close buttons on the main window's analysis tabs.

    Parameters
    ----------
    scheme : Qt.ColorScheme
        Desktop color scheme. An unknown scheme uses the light theme.

    Returns
    -------
    str
        Qt stylesheet defining the close icon, button size and hover background.
    """
    if scheme == Qt.ColorScheme.Dark:
        close_icon = "tab-close-dark.svg"
        hover_color = "#606369"
    else:
        close_icon = "tab-close-light.svg"
        hover_color = "#e3e5e9"

    return f"""
        QTabBar::close-button {{
            image: url("{Path(ICONS_PATH, close_icon).as_posix()}");
            width: 20px;
            height: 20px;
        }}
        QTabBar::close-button:hover {{
            background-color: {hover_color};
            border-radius: 5px;
        }}
    """
