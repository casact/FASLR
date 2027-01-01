"""Application settings screenshots."""

from PyQt6.QtGui import QPixmap

from docs.screenshots.scenes import screenshot
from docs.screenshots.window import capture
from faslr.__main__ import MainWindow
from faslr.constants import CONFIG_TEMPLATES_PATH
from faslr.engine import EngineDialog
from faslr.settings import SettingsDialog


@screenshot("project/settings")
def settings(window: MainWindow):
    """
    Show the startup settings.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with startup preferences.
    """
    dialog = SettingsDialog(config_path=CONFIG_TEMPLATES_PATH)
    return capture(window, dialog, size=(620, 320))


@screenshot("project/plot-settings")
def plot_settings(window: MainWindow):
    """
    Select the plots page in the settings dialog.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with plot preferences.
    """
    dialog = SettingsDialog(config_path=CONFIG_TEMPLATES_PATH)
    plots = dialog.list_model.index(2)
    dialog.list_pane.setCurrentIndex(plots)
    dialog.update_config_layout(plots)
    return capture(window, dialog, size=(620, 320))


@screenshot("project/engine")
def engine(window: MainWindow) -> QPixmap:
    """
    Show the reserving engine dialog in its initial state.

    Parameters
    ----------
    window : MainWindow
        Workspace behind the dialog.

    Returns
    -------
    QPixmap
        Framed workspace with the three engine choices visible.
    """
    return capture(window, EngineDialog(window.menu_bar), size=(320, 135))
