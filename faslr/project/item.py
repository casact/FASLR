from typing import Final

from PyQt6.QtCore import Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QGuiApplication,
    QStandardItem,
)

from faslr.project.manager import ItemKind
from faslr.project.style import (
    DEFAULT_PROJECT_FONT,
    PROJECT_ITEM_TEXT_DARK,
    PROJECT_ITEM_TEXT_LIGHT,
    segment_icon,
)


class ProjectItem(QStandardItem):
    """
    Represents a row in the project tree. Can be nested within other project items.

    Parameters
    ----------
    text : str
        The text label of the project item.
    segment_level : ItemKind
        The item type, either folder or segment.
    font_size : int, optional
        The font size of the label in the project tree.
    set_bold : bool, optional
        Toggle boldface for the text label.
    text_color : QColor, optional
        The color of the text label.
    """

    def __init__(
        self,
        text: str,
        segment_level: ItemKind,
        font_size: int = 12,
        set_bold: bool = False,
        text_color: QColor | None = None,
    ) -> None:
        super().__init__()

        project_font = QFont(DEFAULT_PROJECT_FONT, font_size)
        project_font.setBold(set_bold)

        hints = QGuiApplication.styleHints()
        assert hints is not None
        theme = hints.colorScheme()
        if segment_level == "segment":
            self.setIcon(segment_icon(theme))

        if not text_color:
            self.text_color = (
                PROJECT_ITEM_TEXT_DARK
                if theme == Qt.ColorScheme.Dark
                else PROJECT_ITEM_TEXT_LIGHT
            )
        else:
            self.text_color = text_color

        self.segment_level: Final[ItemKind] = segment_level
        self.text_color = self.text_color
        self.setForeground(self.text_color)
        self.setFont(project_font)
        self.setText(text)

        hints.colorSchemeChanged.connect(self.toggle_light_dark_text)

    def display_path(self) -> str:
        """
        Show the full folder path without using names as identifiers.

        Returns
        -------
        str
            Names from the top-level folder to this item, separated by `` / ``.
        """
        parts = [self.text()]
        parent = self.parent()
        while parent is not None:
            parts.append(parent.text())
            parent = parent.parent()
        return " / ".join(reversed(parts))

    def toggle_light_dark_text(self, theme: Qt.ColorScheme) -> None:
        if self.segment_level == "segment":
            self.setIcon(segment_icon(theme))
        color = (
            QColor(255, 255, 255) if theme == Qt.ColorScheme.Dark else QColor(0, 0, 0)
        )
        self.setForeground(color)
        if self.model():
            idx = self.index()
            self.model().dataChanged.emit(idx, idx)  # noqa
