from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from PyQt6.QtCore import (
    Qt,
    QTimer,
)
from PyQt6.QtWidgets import QApplication
from pytest_mock import MockFixture
from pytestqt.qtbot import QtBot

import faslr.database.core as core
from faslr.__main__ import MainWindow
from faslr.menu import (
    open_discussions,
    open_documentation,
    open_github,
    open_issue,
)

if TYPE_CHECKING:
    from faslr.database.connection import ConnectionDialog
    from faslr.project import ProjectDialog


@pytest.fixture()
def mock_browser(mocker: MockFixture) -> MockFixture:

    mock_browser = mocker.Mock()

    mocker.patch("webbrowser.open", return_value=mock_browser)

    yield mock_browser


@pytest.fixture()
def main_window(qtbot: QtBot, setup_config, sample_db) -> MainWindow:

    core.set_db(sample_db)

    main_window = MainWindow()

    qtbot.addWidget(main_window)

    yield main_window


def test_display_about(main_window) -> None:
    """
    Display the About dialog.

    Parameters
    ----------
    main_window : MainWindow
        Application window under test.
    """
    main_window.menu_bar.display_about()


def test_display_engine(main_window: MainWindow) -> None:
    """
    Test to display the engine dialog.

    Parameters
    ----------
    main_window : MainWindow
        Application window under test.
    """
    main_window.menu_bar.display_engine()


def test_display_edit_connection(qtbot: QtBot, main_window: MainWindow) -> None:
    """
    Tests displaying of the edit connection dialog.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    main_window : MainWindow
        Application window under test.
    """

    def handle_dialog() -> None:
        """Handle the edit connection dialog."""
        dialog: ConnectionDialog = QApplication.activeWindow()

        # qtbot.waitUntil(dialog.isVisible())

        qtbot.mouseClick(
            dialog.button_box.button(dialog.cancel_button),
            Qt.MouseButton.LeftButton,
            delay=1,
        )

    QTimer.singleShot(500, handle_dialog)

    main_window.menu_bar.edit_connection()


def test_display_settings(main_window: MainWindow) -> None:
    """
    Test displaying the settings dialog.

    Parameters
    ----------
    main_window : MainWindow
        Application window under test.
    """
    main_window.menu_bar.display_settings()


def test_new_project(qtbot: QtBot, main_window: MainWindow) -> None:
    """
    Test displaying the new segment dialog.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    main_window : MainWindow
        Application window under test.
    """

    def handle_dialog() -> None:
        """Handle the project dialog."""
        dialog: ProjectDialog = QApplication.activeWindow()

        qtbot.mouseClick(
            dialog.button_box.button(dialog.cancel_button),
            Qt.MouseButton.LeftButton,
            delay=1,
        )

    QTimer.singleShot(500, handle_dialog)

    main_window.menu_bar.new_project()


def test_toggle_project_actions(main_window: MainWindow) -> None:
    """
    Both creation commands follow this window's connection.

    Parameters
    ----------
    main_window : MainWindow
        Application window under test.
    """
    menu = main_window.menu_bar
    for path in (None, core.db):
        main_window.db = path
        menu.toggle_project_actions()
        assert menu.new_action.isEnabled() == (path is not None)
        assert menu.folder_action.isEnabled() == (path is not None)


def test_open_documentation(mock_browser: MockFixture) -> None:
    """
    Test opening the documentation website.

    Parameters
    ----------
    mock_browser : unittest.mock.Mock
        Mock returned by the patched browser opener.
    """
    open_documentation()


def test_open_github(mock_browser: MockFixture) -> None:
    """
    Test opening the GitHub project page.

    Parameters
    ----------
    mock_browser : unittest.mock.Mock
        Mock returned by the patched browser opener.
    """
    open_github()


def test_open_discussions(mock_browser: MockFixture) -> None:
    """
    Test opening the GitHub discussions page.

    Parameters
    ----------
    mock_browser : unittest.mock.Mock
        Mock returned by the patched browser opener.
    """
    open_discussions()


def test_open_issue(mock_browser: MockFixture) -> None:
    """
    Test opening an issue on GitHub.

    Parameters
    ----------
    mock_browser : unittest.mock.Mock
        Mock returned by the patched browser opener.
    """
    open_issue()
