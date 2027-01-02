"""Project explorer and connection screenshots."""

from PyQt6.QtGui import QPixmap

from docs.screenshots.fixtures import (
    project_tree,
    workspace,
)
from docs.screenshots.scenes import screenshot
from docs.screenshots.window import capture
from faslr.__main__ import MainWindow
from faslr.database.connection import ConnectionDialog
from faslr.project import ProjectDialog


@screenshot("project/startup")
def startup(window: MainWindow) -> QPixmap:
    """
    Show the application before opening a database.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with no database connected.
    """
    return capture(window)


@screenshot("project/connection")
def connection(window: MainWindow) -> QPixmap:
    """
    Show the option to create a database.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the database connection dialog.
    """
    dialog = ConnectionDialog(window.menu_bar)
    dialog.new_connection.setChecked(True)
    return capture(window, dialog, size=(340, 132))


@screenshot("project/new-segment")
def new_segment(window: MainWindow) -> QPixmap:
    """
    Name a segment at the top level.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the new segment dialog.
    """
    project_tree(window)
    dialog = ProjectDialog(window)
    dialog.name_edit.setText("Personal Auto BI")
    dialog.submit_button.setFocus()
    return capture(window, dialog)


@screenshot("project/move-segment")
def move_segment(window: MainWindow) -> QPixmap:
    """
    Preview moving a segment under California.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with California selected as the destination folder.
    """
    ca = project_tree(window)
    manager = window.project_model.manager
    assert manager is not None
    segment = manager.save("segment", "Personal Auto BI")
    window.project_pane.refresh(segment)
    dialog = ProjectDialog(window, item=window.project_model.items[segment])
    dialog.folder_combo.setCurrentIndex(dialog.folder_combo.findData(ca))
    dialog.submit_button.setFocus()
    return capture(window, dialog)


@screenshot("project/main-window")
def main_window(window: MainWindow) -> QPixmap:
    """
    Show the populated project tree.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the populated project tree.
    """
    workspace(window)
    return capture(window)
