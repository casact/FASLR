from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication

from faslr.project.item import ProjectItem


def test_project_item(qapp: QApplication) -> None:
    """
    Segments have an icon as soon as they enter the explorer.

    Parameters
    ----------
    qapp : QApplication
        Qt application used to create and render icons.
    """
    project_item = ProjectItem(text="My Project", segment_level="segment")

    assert project_item.text() == "My Project"
    assert not project_item.icon().isNull()


def test_segment_icon(qapp: QApplication) -> None:
    """
    Keep the six cells in loss-triangle orientation through theme changes.

    Parameters
    ----------
    qapp : QApplication
        Qt application used to create and render icons.
    """
    item = ProjectItem("Auto", "segment")
    for theme, blue in (
        (Qt.ColorScheme.Light, "#2255ba"),
        (Qt.ColorScheme.Dark, "#90b9ff"),
    ):
        item.toggle_light_dark_text(theme)
        for mode, expected in (
            (QIcon.Mode.Normal, blue),
            (QIcon.Mode.Selected, "#ffffff"),
        ):
            image = item.icon().pixmap(16, 16, mode).toImage()
            for row in range(3):
                for column in range(3):
                    pixel = image.pixelColor(3 + 5 * column, 3 + 5 * row)
                    if row + column < 3:
                        assert pixel.name() == expected
                    else:
                        assert pixel.alpha() == 0
            assert image.pixelColor(5, 3).alpha() == 0
