from __future__ import annotations

import os
from typing import TYPE_CHECKING

from PyQt6.QtCore import Qt
from PyQt6.QtGui import (
    QAction,
    QGuiApplication,
    QIcon,
    QKeySequence,
)

if TYPE_CHECKING:
    from typing import Callable

    from PyQt6.QtWidgets import QMenuBar


class MenuAction(QAction):
    """A menu action with an optional shortcut, status tip and handler."""

    def __init__(
        self,
        icon_path: str | None = None,
        text: str | None = None,
        shortcut: str | None = None,
        status_tip: str | None = None,
        connection: Callable | None = None,
        parent: QMenuBar | None = None,
    ):
        """
        Create a menu action and connect it to its handler.

        Parameters
        ----------
        icon_path : str, optional
            The path to the icon.
        text : str, optional
            The text of the menu action.
        shortcut : str, optional
            The keyboard shortcut sequence of the action.
        status_tip : str, optional
            The status tip shown at the bottom of the main window.
        connection : Callable, optional
            The function that gets run when the action is triggered.
        parent : QMenuBar, optional
            Parent widget that owns this control.
        """
        super().__init__(text, parent)
        if icon_path:
            root, ext = os.path.splitext(icon_path)
            self.light_path = icon_path
            self.dark_path = root + "_white" + ext
            self.apply_theme(QGuiApplication.styleHints().colorScheme())  # noqa
            QGuiApplication.styleHints().colorSchemeChanged.connect(self.apply_theme)  # noqa

        if shortcut:
            self.setShortcut(QKeySequence(shortcut))

        if status_tip:
            self.setStatusTip(status_tip)

        if connection:
            self.triggered.connect(connection)

    def apply_theme(self, scheme: Qt.ColorScheme) -> None:
        """
        Toggle light/dark mode based on the supplied color scheme.

        Parameters
        ----------
        scheme : Qt.ColorScheme
            Color scheme to apply.
        """
        path = self.dark_path if scheme == Qt.ColorScheme.Dark else self.light_path
        self.setIcon(QIcon(path))
