"""Data import screenshots."""

from PyQt6.QtGui import QPixmap

from docs.screenshots import fixtures
from docs.screenshots.scenes import screenshot
from docs.screenshots.window import capture
from faslr.__main__ import MainWindow


@screenshot("data/empty-views")
def empty_views(window: MainWindow) -> QPixmap:
    """
    Show a segment with no saved data.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with an empty data view list.
    """
    fixtures.empty_views(window)
    return capture(window)


@screenshot("data/import-wizard")
def import_wizard(window: MainWindow) -> QPixmap:
    """
    Show the import wizard before choosing a file.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the blank import dialog.
    """
    return capture(window, fixtures.import_wizard(window))


@screenshot("data/mapped-import")
def mapped_import(window: MainWindow) -> QPixmap:
    """
    Show the selected CSV columns.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the CSV column mappings.
    """
    return capture(window, fixtures.mapped_import(window))


@screenshot("data/saved-views")
def saved_views(window: MainWindow) -> QPixmap:
    """
    Show the saved Auto BI view.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the saved Auto BI data view.
    """
    fixtures.saved_views(window)
    return capture(window)


@screenshot("data/imported-triangle")
def imported_triangle(window: MainWindow) -> QPixmap:
    """
    Open the saved triangle from its data view.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the imported triangle.
    """
    pane = fixtures.saved_views(window)
    pane.data_view.open_triangle(pane.data_model.index(0, 0))
    return capture(window)
