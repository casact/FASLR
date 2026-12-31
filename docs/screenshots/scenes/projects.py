"""Project explorer and connection screenshots."""

from docs.screenshots.fixtures import (
    project_tree,
    workspace,
)
from docs.screenshots.scenes import screenshot
from docs.screenshots.window import capture
from faslr.__main__ import MainWindow
from faslr.connection import ConnectionDialog


@screenshot("project/startup")
def startup(window: MainWindow):
    """Show the application before opening a database.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with no database connected.
    :rtype: QPixmap
    """
    return capture(window)


@screenshot("project/connection")
def connection(window: MainWindow):
    """Show the option to create a database.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with the database connection dialog.
    :rtype: QPixmap
    """
    dialog = ConnectionDialog(window.menu_bar)
    dialog.new_connection.setChecked(True)
    return capture(window, dialog, size=(340, 132))


@screenshot("project/new-project")
def new_project(window: MainWindow):
    """Show the country, state and line of business for a new project.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with the completed New Project dialog.
    :rtype: QPixmap
    """
    dialog = project_tree(window)
    dialog.button_box.button(dialog.ok_button).setFocus()
    return capture(window, dialog)


@screenshot("project/main-window")
def main_window(window: MainWindow):
    """Show the populated project tree.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with the populated project tree.
    :rtype: QPixmap
    """
    workspace(window)
    return capture(window)
