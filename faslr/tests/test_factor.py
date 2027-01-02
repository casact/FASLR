from unittest.mock import patch

import pytest
from pynput.keyboard import (
    Controller,
    Key,
)
from PyQt6.QtCore import (
    Qt,
    QTimer,
)
from PyQt6.QtGui import (
    QColor,
    QStyleHints,
)
from PyQt6.QtWidgets import QApplication
from pytestqt.qtbot import QtBot

from faslr.factor import AddLDFDialog
from faslr.methods.development import DevelopmentTab
from faslr.style.triangle import (
    LOWER_DIAG_COLOR_DARK,
    LOWER_DIAG_COLOR_LIGHT,
    MAIN_TRIANGLE_COLOR,
)
from faslr.utilities.sample import load_sample


@pytest.fixture()
def development_tab(qtbot: QtBot) -> DevelopmentTab:
    """
    Set up development tab with some sample data for testing.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.

    Yields
    ------
    DevelopmentTab
        Development tab initialized with the sample claims triangle.
    """
    us_auto = load_sample("us_industry_auto")

    tab = DevelopmentTab(triangle=us_auto, column="Paid Claims")

    qtbot.addWidget(tab)

    yield tab


def test_dark_factor_colors(development_tab):
    """
    Use palette text on dark cells and contrasting text on heatmap fills.

    Parameters
    ----------
    development_tab : DevelopmentTab
        Fixture displaying paid claims from the US Auto triangle.
    """
    model = development_tab.factor_model
    first = model.index(0, 0)
    with patch.object(QStyleHints, "colorScheme", return_value=Qt.ColorScheme.Dark):
        assert first.data(Qt.ItemDataRole.BackgroundRole) is None
        assert first.data(Qt.ItemDataRole.ForegroundRole) is None
        assert (
            model.index(4, 5).data(Qt.ItemDataRole.BackgroundRole)
            == LOWER_DIAG_COLOR_DARK
        )
        model.heatmap_checked = True
        model.heatmap_frame.iat[0, 0] = "#f5f5f5"
        assert first.data(Qt.ItemDataRole.ForegroundRole) == QColor("black")
        model.heatmap_frame.iat[0, 0] = "#222288"
        assert first.data(Qt.ItemDataRole.ForegroundRole) == QColor("white")


@patch.object(QStyleHints, "colorScheme", new=lambda self: Qt.ColorScheme.Light)
def test_factor_data(development_tab):

    idx = development_tab.factor_model.index(0, 10)
    ultimate_nonblank_value = development_tab.factor_model.data(
        index=idx, role=Qt.ItemDataRole.DisplayRole
    )

    assert ultimate_nonblank_value == "47,644,187"

    idx = development_tab.factor_model.index(10, 10)

    ultimate_blank_value = development_tab.factor_model.data(
        index=idx, role=Qt.ItemDataRole.DisplayRole
    )

    assert ultimate_blank_value == ""

    idx = development_tab.factor_model.index(14, 0)

    cdf_blank_value = development_tab.factor_model.data(
        index=idx, role=Qt.ItemDataRole.DisplayRole
    )

    assert cdf_blank_value == ""

    idx = development_tab.factor_model.index(4, 5)

    lower_diag_blank_value = development_tab.factor_model.data(
        index=idx, role=Qt.ItemDataRole.DisplayRole
    )

    lower_diag_blank_back = development_tab.factor_model.data(
        index=idx, role=Qt.ItemDataRole.BackgroundRole
    )

    assert lower_diag_blank_value == ""
    assert lower_diag_blank_back == LOWER_DIAG_COLOR_LIGHT

    idx = development_tab.factor_model.index(0, 0)

    first_ratio = development_tab.factor_model.data(
        index=idx, role=Qt.ItemDataRole.DisplayRole
    )

    first_alignment = development_tab.factor_model.data(
        index=idx, role=Qt.ItemDataRole.TextAlignmentRole
    )

    first_back = development_tab.factor_model.data(
        index=idx, role=Qt.ItemDataRole.BackgroundRole
    )

    assert first_ratio == "1.792"

    assert first_alignment == Qt.AlignmentFlag.AlignRight

    assert first_back == MAIN_TRIANGLE_COLOR


# def test_add_vol_wtd(qtbot: QtBot, development_tab: DevelopmentTab) -> None:
#     """
#     Add the three-year volume-weighted average in the LDF dialog.
#
#     Parameters
#     ----------
#     qtbot : QtBot
#         Qt test fixture for interacting with the dialog.
#     development_tab : DevelopmentTab
#         Development tab containing the LDF table.
#     """
#
#     def handle_dialog():
#
#         dialog: LDFAverageBox  = QApplication.activeWindow()
#
#         dialog.
#
#         qtbot.


def test_add_ldf_average(qtbot: QtBot, development_tab: DevelopmentTab) -> None:

    def handle_add_avg_box():

        keyboard = Controller()

        dialog: AddLDFDialog = QApplication.activeWindow()

        qtbot.addWidget(dialog)

        keyboard.tap(Key.tab)
        keyboard.tap(Key.tab)
        keyboard.type("Test Average")
        keyboard.tap(Key.enter)

    qtbot.mouseClick(development_tab.add_ldf_btn, Qt.MouseButton.LeftButton, delay=1)

    QTimer.singleShot(500, handle_add_avg_box)

    qtbot.mouseClick(
        development_tab.ldf_average_box.add_average_button,
        Qt.MouseButton.LeftButton,
        delay=1,
    )


def test_add_ldf_cancel(qtbot: QtBot, development_tab: DevelopmentTab) -> None:

    def handle_add_avg_box():

        dialog: AddLDFDialog = QApplication.activeWindow()

        qtbot.addWidget(dialog)

        dialog.button_box.rejected.emit()

    qtbot.mouseClick(development_tab.add_ldf_btn, Qt.MouseButton.LeftButton, delay=1)

    QTimer.singleShot(500, handle_add_avg_box)

    qtbot.mouseClick(
        development_tab.ldf_average_box.add_average_button,
        Qt.MouseButton.LeftButton,
        delay=1,
    )


def test_select_average_without_exclusions(development_tab):
    """
    Selecting an average before excluding any link ratio must be valid.

    Parameters
    ----------
    development_tab : DevelopmentTab
        Fixture displaying paid claims from the US Auto triangle.
    """
    model = development_tab.factor_model
    row = model.triangle_spacer_row
    expected = model._data.iloc[row, : model.link_frame.shape[1]].to_numpy()
    model.select_ldf_row(model.index(row, 0))
    assert (model.selected_row.iloc[0].to_numpy() == expected).all()
