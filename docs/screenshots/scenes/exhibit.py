"""Exhibit builder screenshots."""

import chainladder as cl

from docs.screenshots.fixtures import (
    show_tool,
    workspace,
)
from docs.screenshots.scenes import screenshot
from docs.screenshots.window import capture
from faslr.__main__ import MainWindow
from faslr.exhibit import ExhibitBuilder
from faslr.utilities.sample import load_sample


@screenshot("analysis/exhibit-builder")
def exhibit_builder(window: MainWindow):
    """
    Add the first four columns to the exhibit.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the first four exhibit columns.
    """
    workspace(window)
    triangle = load_sample("xyz")
    builder = ExhibitBuilder(
        triangles=[
            cl.Chainladder().fit(cl.Development().fit_transform(triangle[column]))
            for column in ("Paid Claims", "Reported Claims")
        ]
    )
    for row in range(4):
        view = builder.model_tabs.currentWidget().list_view
        view.setCurrentIndex(view.model().index(row, 0))
        builder.input_btns.add_column_btn.click()
    show_tool(window, builder)
    return capture(window)
