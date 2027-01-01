from functools import cache

from PyQt6.QtCore import Qt
from PyQt6.QtGui import (
    QColor,
    QIcon,
    QPainter,
    QPixmap,
)

DEFAULT_PROJECT_FONT = "Ubuntu Regular"

PROJECT_ITEM_TEXT_LIGHT = QColor(0, 0, 0)

PROJECT_ITEM_TEXT_DARK = QColor(255, 255, 255)


@cache
def segment_icon(theme: Qt.ColorScheme) -> QIcon:
    """
    Draw a six-cell loss triangle on a pixel-aligned 16 px grid.

    Parameters
    ----------
    theme : Qt.ColorScheme
        Color scheme that determines the normal icon color.

    Returns
    -------
    QIcon
        Segment icon with normal and selected states at 1× and 2× scale.
    """
    icon = QIcon()
    blue = QColor("#90b9ff" if theme == Qt.ColorScheme.Dark else "#2255ba")
    for mode, color in (
        (QIcon.Mode.Normal, blue),
        (QIcon.Mode.Selected, QColor("white")),
    ):
        for scale in (1, 2):
            pixmap = QPixmap(16 * scale, 16 * scale)
            pixmap.fill(Qt.GlobalColor.transparent)
            pixmap.setDevicePixelRatio(scale)
            with QPainter(pixmap) as painter:
                for row in range(3):
                    for column in range(3 - row):
                        painter.fillRect(1 + 5 * column, 1 + 5 * row, 4, 4, color)
            icon.addPixmap(pixmap, mode)
    return icon
