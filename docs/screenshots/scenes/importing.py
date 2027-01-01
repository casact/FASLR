"""Data import screenshots."""

from PyQt6.QtGui import QPixmap

from docs.screenshots import fixtures
from docs.screenshots.scenes import screenshot
from docs.screenshots.window import capture
from faslr.__main__ import MainWindow


@screenshot("data/empty-views")
def empty_views(window: MainWindow) -> QPixmap:
    """Show a segment with no saved data.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with an empty data view list.
    :rtype: QPixmap
    """
    fixtures.empty_views(window)
    return capture(window)


@screenshot("data/import-wizard")
def import_wizard(window: MainWindow) -> QPixmap:
    """Show the import wizard before choosing a file.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with the blank import dialog.
    :rtype: QPixmap
    """
    return capture(window, fixtures.import_wizard(window))


@screenshot("data/mapped-import")
def mapped_import(window: MainWindow) -> QPixmap:
    """Show the selected CSV columns.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with the CSV column mappings.
    :rtype: QPixmap
    """
    return capture(window, fixtures.mapped_import(window))


@screenshot("data/saved-views")
def saved_views(window: MainWindow) -> QPixmap:
    """Show the saved Auto BI view.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with the saved Auto BI data view.
    :rtype: QPixmap
    """
    fixtures.saved_views(window)
    return capture(window)


@screenshot("data/imported-triangle")
def imported_triangle(window: MainWindow) -> QPixmap:
    """Open the saved triangle from its data view.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with the imported triangle.
    :rtype: QPixmap
    """
    pane = fixtures.saved_views(window)
    pane.data_view.open_triangle(pane.data_model.index(0, 0))
    return capture(window)
