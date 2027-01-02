import chainladder as cl
import pytest
from pytestqt.qtbot import QtBot

from faslr.tail import (
    TailPane,
    TailTableModel,
    TailTableView,
)


@pytest.fixture()
def tail_pane(qtbot: QtBot) -> TailPane:
    """
    Create the shared tail analysis pane for tests.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.

    Yields
    ------
    TailPane
        Tail analysis pane initialized with the general insurance triangle.
    """
    triangle = cl.load_sample("genins")
    tail_pane = TailPane(triangle=triangle)

    qtbot.addWidget(tail_pane)

    yield tail_pane


def test_tail_constant(tail_pane: TailPane) -> None:
    """
    Test constant tail type.

    Parameters
    ----------
    tail_pane : TailPane
        Tail analysis pane populated with the sample triangle.
    """
    tail_pane.tail_candidates[0].gb_tail_type.constant_btn.setChecked(True)


def test_tail_curve(tail_pane: TailPane) -> None:
    """
    Test curve tail type.

    Parameters
    ----------
    tail_pane : TailPane
        Tail analysis pane populated with the sample triangle.
    """
    tail_pane.tail_candidates[0].gb_tail_type.curve_btn.setChecked(True)


def test_tail_bondy(tail_pane: TailPane) -> None:
    """
    Test Bondy tail type.

    Parameters
    ----------
    tail_pane : TailPane
        Tail analysis pane populated with the sample triangle.
    """
    tail_pane.tail_candidates[0].gb_tail_type.bondy_btn.setChecked(True)


def test_tail_clark(tail_pane: TailPane) -> None:
    """
    Test Clark tail type.

    Parameters
    ----------
    tail_pane : TailPane
        Tail analysis pane populated with the sample triangle.
    """
    tail_pane.tail_candidates[0].gb_tail_type.clark_btn.setChecked(True)


def test_tail_bar(tail_pane: TailPane) -> None:
    """
    Test toggling of tail comparison bar chart.

    Parameters
    ----------
    tail_pane : TailPane
        Tail analysis pane populated with the sample triangle.
    """
    tail_pane.graph_toggle_btns.tail_comps_btn.click()


def test_tail_extrap(tail_pane: TailPane) -> None:
    """
    Test toggling of tail extrapolation chart.

    Parameters
    ----------
    tail_pane : TailPane
        Tail analysis pane populated with the sample triangle.
    """
    tail_pane.graph_toggle_btns.extrap_btn.click()


def test_tail_fit(tail_pane: TailPane) -> None:
    """
    Test toggling of regression chart type.

    Parameters
    ----------
    tail_pane : TailPane
        Tail analysis pane populated with the sample triangle.
    """
    tail_pane.tail_candidates[0].gb_tail_type.curve_btn.setChecked(True)
    tail_pane.graph_toggle_btns.reg_btn.click()


def test_add_tail_candidate(tail_pane: TailPane) -> None:
    """
    Test adding a tail candidate.

    Parameters
    ----------
    tail_pane : TailPane
        Tail analysis pane populated with the sample triangle.
    """
    tail_pane.config_tabs.add_remove_btns.add_btn.click()


def test_remove_tail_candidate(tail_pane: TailPane) -> None:
    """
    Test removing a tail candidate.

    Parameters
    ----------
    tail_pane : TailPane
        Tail analysis pane populated with the sample triangle.
    """
    tail_pane.config_tabs.add_remove_btns.add_btn.click()
    tail_pane.config_tabs.add_remove_btns.remove_btn.click()


def test_tail_table_view(qtbot: QtBot) -> None:

    tail_table_model = TailTableModel()

    tail_table_view = TailTableView()

    qtbot.addWidget(tail_table_view)

    tail_table_view.setModel(tail_table_model)
