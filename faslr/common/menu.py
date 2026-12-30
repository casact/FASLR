from __future__ import annotations

import os

from PyQt6.QtCore import Qt

from PyQt6.QtGui import (
    QAction,
    QGuiApplication,
    QKeySequence,
    QIcon
)

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PyQt6.QtWidgets import QMenuBar
    from typing import Callable


class MenuAction(QAction):
    """
    Wrapper around QAction that automatically triggers shortcut, status tip, and connection methods that
    are commonly used shortly after initialization.
    """
    def __init__(
            self,
            icon_path: str | None = None,
            text: str | None = None,
            shortcut: str | None = None,
            status_tip: str | None = None,
            connection: Callable | None= None,
            parent: QMenuBar | None = None
    ):
        """

        Parameters
        ----------
        icon_path: str, optional
            The path to the icon.
        text: str, optional
            The text of the menu action.
        shortcut: str, optional
            The keyboard shortcut sequence of the action.
        status_tip: str, optional
            The status tip shown at the bottom of the main window.
        connection: Callable, optional
            The function that gets run when the action is triggered.
        parent: QMenuBar, optional
        """
        super().__init__(text, parent)
        if icon_path:
            root, ext = os.path.splitext(icon_path)
            self.light_path = icon_path
            self.dark_path = root + '_white' + ext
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
        scheme: Qt.ColorScheme

        Returns
        -------
        None

        """
        path = self.dark_path if scheme == Qt.ColorScheme.Dark else self.light_path
        self.setIcon(QIcon(path))
