"""Tail analysis and the reserving rotation illustration."""

import runpy
from pathlib import Path

import chainladder as cl
import matplotlib.pyplot as plt
from matplotlib.text import Annotation
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication

from docs.screenshots.fixtures import (
    show_tool,
    workspace,
)
from docs.screenshots.scenes import screenshot
from docs.screenshots.window import capture
from faslr.__main__ import MainWindow
from faslr.tail import TailPane


def is_dark() -> bool:
    """Check the palette selected by the screenshot renderer.

    :return: True if Qt reports a dark color scheme.
    :rtype: bool
    """
    hints = QApplication.styleHints()
    return hints is not None and hints.colorScheme() == Qt.ColorScheme.Dark


def chart_style():
    """Use contrasting chart and text colors for the current application theme.

    :rtype: None
    """
    if is_dark():
        plt.style.use("dark_background")
        plt.rcParams["axes.facecolor"] = plt.rcParams["figure.facecolor"] = "#242424"


def style_chart(figure):
    """Remove xkcd's white halos on light lettering against a dark canvas.

    :param figure: Figure to restyle and redraw in place in dark mode.
    :type figure: matplotlib.figure.Figure
    :rtype: None
    """
    if is_dark():
        figure.set_facecolor(plt.rcParams["figure.facecolor"])
        for artist in figure.findobj():
            if isinstance(artist, Annotation) and artist.arrow_patch:
                artist.arrow_patch.set_path_effects([])
                artist.arrow_patch.set_color(plt.rcParams["text.color"])
            if artist.get_path_effects():
                artist.set_path_effects([])
        figure.canvas.draw()


@screenshot("analysis/rotation")
def rotation(_window: MainWindow):
    """Render the standalone reserving rotation chart.

    :param _window: Unused main window required by the scene interface.
    :return: Rotation chart styled for the active theme.
    :rtype: matplotlib.figure.Figure
    """
    chart_style()
    runpy.run_path(
        str(Path(__file__).parents[2] / "_static/xkcd_reserving_rotation.py")
    )
    style_chart(plt.gcf())
    return plt.gcf()


def tail_fixture(window: MainWindow, *, use_xkcd: bool) -> TailPane:
    """Fit a curve to the quarterly paid claims triangle.

    :param window: Main window supplied by the scene renderer.
    :param use_xkcd: Whether to draw the chart in a hand-drawn style.
    :return: Active tail analysis pane with the curve method selected.
    :rtype: TailPane
    """
    workspace(window)
    chart_style()
    pane = TailPane(triangle=cl.load_sample("quarterly")["paid"], xkcd=use_xkcd)
    pane.tail_candidates[0].gb_tail_type.curve_btn.setChecked(True)
    style_chart(pane.sc.figure)
    show_tool(window, pane)
    return pane


@screenshot("analysis/tail-regular")
def regular(window: MainWindow):
    """Show the standard curve plot.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with the fitted tail curve.
    :rtype: QPixmap
    """
    tail_fixture(window, use_xkcd=False)
    return capture(window)


@screenshot("analysis/tail-xkcd")
def xkcd(window: MainWindow):
    """Show the hand-drawn curve plot.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with the hand-drawn tail curve.
    :rtype: QPixmap
    """
    tail_fixture(window, use_xkcd=True)
    return capture(window)


@screenshot("analysis/tail-regression")
def regression(window: MainWindow):
    """Display the regression plot in the hand-drawn style.

    :param window: Main window supplied by the scene renderer.
    :return: Framed workspace with the hand-drawn regression plot.
    :rtype: QPixmap
    """
    pane = tail_fixture(window, use_xkcd=True)
    pane.toggle_chart("reg_btn")
    style_chart(pane.sc.figure)
    return capture(window)
