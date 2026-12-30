"""
Contains the menu bar of the main window i.e., the horizontal bar that has stuff like File, Edit, Tools, About, etc.
"""
from __future__ import annotations

import webbrowser

from faslr.about import AboutDialog

from faslr.connection import ConnectionDialog

from faslr.constants import (
    CONFIG_PATH,
    DISCUSSIONS_URL,
    DOCUMENTATION_URL,
    GITHUB_URL,
    ICONS_PATH,
    ISSUES_URL,
    OCTICONS_PATH
)

from faslr.common.menu import MenuAction

import faslr.core as core

from faslr.engine import EngineDialog

from faslr.project import ProjectDialog

from faslr.settings import SettingsDialog

from PyQt6.QtWidgets import (
    QMenu,
    QMenuBar
)

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma no coverage
    from faslr.__main__ import MainWindow


class MainMenuBar(QMenuBar):
    def __init__(
            self,
            parent: MainWindow = None,
    ):
        super().__init__(parent)

        self.parent = parent

        self.connection_action = MenuAction(
            icon_path=ICONS_PATH + "db.svg",
            text="&Connection",
            shortcut="Ctrl+Shift+c",
            status_tip="Edit database connection.",
            connection=self.edit_connection,
            parent=self
        )

        self.new_action = MenuAction(
            text="&New Project",
            shortcut="Ctrl+n",
            status_tip="Create new project.",
            connection=self.new_project,
            parent=self
        )

        self.import_action = MenuAction(
            text="&Import Project",
            shortcut="Ctrl+Shift+i",
            status_tip="Import a project from another data source."
        )

        self.engine_action = MenuAction(
            text="&Select Engine",
            shortcut="Ctrl+shift+e",
            status_tip="Select a reserving engine.",
            connection=self.display_engine
        )

        self.settings_action = MenuAction(
            text="&Settings",
            shortcut="Ctrl+Shift+t",
            status_tip="Open settings dialog box.",
            connection=self.display_settings
        )

        self.about_action = MenuAction(
            text="&About",
            status_tip="About",
            connection=self.display_about,
            parent=self

        )

        self.documentation_action = MenuAction(
            icon_path=ICONS_PATH + "open-in-browser.svg",
            text="&Documentation",
            status_tip="Go to the documentation website.",
            shortcut="F1",
            connection=open_documentation,
            parent=self
        )

        self.github_action = MenuAction(
            icon_path=ICONS_PATH + "github.svg",
            text="&GitHub Repo",
            status_tip="Go to the GitHub Repo.",
            connection=open_github,
            parent=self
        )

        self.discussions_action = MenuAction(
            icon_path=OCTICONS_PATH + "comment-discussion-24.svg",
            text="&Discussion Board",
            status_tip="Go to the discussion board.",
            connection=open_discussions
        )

        self.issues_action = MenuAction(
            icon_path=ICONS_PATH + "kanban-board.svg",
            text="&Open an Issue",
            status_tip="Open an issue on GitHub.",
            connection=open_issue
        )

        file_menu = QMenu("&File", self)
        self.addMenu(file_menu)

        edit_menu = QMenu("&Edit", self)
        self.addMenu(edit_menu)

        tools_menu = QMenu("&Tools", self)
        self.addMenu(tools_menu)

        help_menu = QMenu("&Help", self)
        self.addMenu(help_menu)

        file_menu.addAction(self.connection_action)
        file_menu.addSeparator()
        file_menu.addAction(self.new_action)
        file_menu.addAction(self.import_action)
        file_menu.addSeparator()
        file_menu.addAction(self.settings_action)

        tools_menu.addAction(self.engine_action)

        help_menu.addAction(self.documentation_action)
        help_menu.addSeparator()
        help_menu.addAction(self.github_action)
        help_menu.addAction(self.discussions_action)
        help_menu.addAction(self.issues_action)
        help_menu.addSeparator()
        help_menu.addAction(self.about_action)

    def edit_connection(self) -> None:
        # function triggers the connection dialog box to connect to a database
        dlg = ConnectionDialog(
            parent=self
        )
        dlg.exec()

    def display_engine(self) -> None:
        dlg = EngineDialog(self)
        dlg.show()

    def display_about(self) -> None:
        # function to display about dialog box
        dlg = AboutDialog(self)
        dlg.show()

    def new_project(self) -> None:
        # function to display new project dialog box
        dlg = ProjectDialog(
            parent=self.parent
        )
        dlg.exec()

    def display_settings(self) -> None:
        # launch settings window
        dlg = SettingsDialog(
            parent=self,
            config_path=CONFIG_PATH
        )
        dlg.show()

    def toggle_project_actions(self) -> None:
        # disable project-based menu items until connection is established

        if core.connection_established:
            self.new_action.setEnabled(True)

        else:
            self.new_action.setEnabled(False)


def open_documentation() -> None:
    # Open the documentation website in the browser

    webbrowser.open(
        url=DOCUMENTATION_URL,
        new=0,
        autoraise=True
    )


def open_github() -> None:

    webbrowser.open(
        url=GITHUB_URL,
        new=0,
        autoraise=True
    )


def open_discussions() -> None:

    webbrowser.open(
        url=DISCUSSIONS_URL,
        new=0,
        autoraise=True
    )


def open_issue() -> None:

    webbrowser.open(
        url=ISSUES_URL,
        new=0,
        autoraise=True
    )
