"""Triangle diagnostics screenshots."""

from docs.screenshots.fixtures import workspace
from docs.screenshots.scenes import screenshot
from docs.screenshots.window import capture
from faslr.__main__ import MainWindow


@screenshot("analysis/mack-diagnostics")
def mack_diagnostics(window: MainWindow):
    """Display Mack diagnostics for the Auto triangle.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with the Mack diagnostic results.
    :rtype: QPixmap
    """
    workspace(window)
    window.analysis_pane.setCurrentWidget(window.auto_tab)
    window.auto_tab.value_box.setCurrentText("Diagnostics")
    return capture(window)
