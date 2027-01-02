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
    """
    Check the palette selected by the screenshot renderer.

    Returns
    -------
    bool
        True if Qt reports a dark color scheme.
    """
    hints = QApplication.styleHints()
    return hints is not None and hints.colorScheme() == Qt.ColorScheme.Dark


def chart_style():
    """Use contrasting chart and text colors for the current application theme."""
    if is_dark():
        plt.style.use("dark_background")
        plt.rcParams["axes.facecolor"] = plt.rcParams["figure.facecolor"] = "#242424"


def style_chart(figure):
    """
    Remove xkcd's white halos on light lettering against a dark canvas.

    Parameters
    ----------
    figure : matplotlib.figure.Figure
        Figure to restyle and redraw in place in dark mode.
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
    """
    Render the standalone reserving rotation chart.

    Parameters
    ----------
    _window : MainWindow
        Unused main window required by the scene interface.

    Returns
    -------
    matplotlib.figure.Figure
        Rotation chart styled for the active theme.
    """
    chart_style()
    runpy.run_path(
        str(Path(__file__).parents[2] / "_static/xkcd_reserving_rotation.py")
    )
    style_chart(plt.gcf())
    return plt.gcf()


def tail_fixture(window: MainWindow, *, use_xkcd: bool) -> TailPane:
    """
    Fit a curve to the quarterly paid claims triangle.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.
    use_xkcd : bool
        Whether to draw the chart in a hand-drawn style.

    Returns
    -------
    TailPane
        Active tail analysis pane with the curve method selected.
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
    """
    Show the standard curve plot.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the fitted tail curve.
    """
    tail_fixture(window, use_xkcd=False)
    return capture(window)


@screenshot("analysis/tail-xkcd")
def xkcd(window: MainWindow):
    """
    Show the hand-drawn curve plot.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the hand-drawn tail curve.
    """
    tail_fixture(window, use_xkcd=True)
    return capture(window)


@screenshot("analysis/tail-regression")
def regression(window: MainWindow):
    """
    Display the regression plot in the hand-drawn style.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the hand-drawn regression plot.
    """
    pane = tail_fixture(window, use_xkcd=True)
    pane.toggle_chart("reg_btn")
    style_chart(pane.sc.figure)
    return capture(window)
