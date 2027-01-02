from __future__ import annotations

from typing import TYPE_CHECKING

import chainladder as cl
import pandas as pd
import pytest
from PyQt6.QtCore import (
    Qt,
    QTimer,
)
from PyQt6.QtWidgets import QApplication
from pytestqt.qtbot import QtBot

import faslr.database.core as core
from faslr.index import (
    IndexInventory,
    calculate_index_factors,
)
from faslr.methods.expected_loss import ExpectedLossWidget
from faslr.utilities import (
    auto_bi_olep,
    load_sample,
    subset_dict,
)
from faslr.utilities.sample import tort_index

if TYPE_CHECKING:
    from pandas import DataFrame


@pytest.fixture()
def f_core(sample_db: str, setup_config: str):
    """
    Fixture to initialize the FASLR core.

    Parameters
    ----------
    sample_db : str
        Path to a temporary copy of the sample database.
    setup_config : pathlib.Path
        Temporary application configuration file.

    Yields
    ------
    module
        FASLR core module connected to the temporary database.
    """
    core.set_db(sample_db)

    yield core


@pytest.fixture()
def df_tort_index(input_idx: dict = tort_index) -> DataFrame:
    """
    Sample tort reform index in DataFrame format.

    Parameters
    ----------
    input_idx : dict, optional
        An input index in dictionary format.

    Returns
    -------
    DataFrame
        The resulting index as a DataFrame.
    """
    sub_tort = subset_dict(
        input_dict=input_idx,
        keys=[
            "Origin",
            "Change",
        ],
    )

    # These are the expected factors to be calculated.
    sub_tort["Factor"] = [
        0.67,
        0.67,
        0.67,
        0.67,
        0.75,
        1,
        1,
        1,
        1,
    ]

    df_res = pd.DataFrame(sub_tort)

    return df_res


@pytest.fixture()
def expected_loss(qtbot: QtBot, f_core) -> ExpectedLossWidget:
    """
    Build the XYZ expected loss widget against the sample database.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    f_core : module
        FASLR core module connected to the test database.

    Yields
    ------
    ExpectedLossWidget
        Expected loss widget populated with the XYZ example.
    """
    triangle = load_sample("xyz")
    reported = triangle["Reported Claims"]
    paid = triangle["Paid Claims"]

    reported_dev = cl.TailConstant(tail=1.005).fit_transform(reported)
    reported_ult = cl.Chainladder().fit(reported_dev)

    paid_dev = cl.TailConstant(tail=1.05).fit_transform(paid)
    paid_ult = cl.Chainladder().fit(paid_dev)

    averages = pd.DataFrame(
        [
            [
                True,
                "3-year Straight",
                "Straight",
                "3",
            ]
        ],
        columns=[
            "Selected",
            "Label",
            "Type",
            "Number of Years",
        ],
    )

    widget = ExpectedLossWidget(
        triangles=[
            reported_ult,
            paid_ult,
        ],
        premium=auto_bi_olep,
        averages=averages,
    )

    qtbot.addWidget(widget)

    yield widget


def test_index_inventory(qtbot: QtBot, f_core) -> None:
    """
    Test the index inventory widget.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    f_core : module
        FASLR core module connected to the test database.
    """
    index_inventory = IndexInventory()

    qtbot.addWidget(index_inventory)

    idx = index_inventory.inventory_model.index(0, 0)

    index_test = index_inventory.inventory_model.data(
        index=idx, role=Qt.ItemDataRole.DisplayRole
    )

    assert index_test == "1"

    vertical_test = index_inventory.inventory_model.headerData(
        p_int=0,
        role=Qt.ItemDataRole.DisplayRole,
        qt_orientation=Qt.Orientation.Vertical,
    )

    assert vertical_test == "0"

    index_inventory.add_indexes()


def test_calculate_index_factors(df_tort_index: DataFrame) -> None:
    """
    Check the calculated factors against the sample tort reform index.

    Parameters
    ----------
    df_tort_index : DataFrame
        Sample tort reform index with annual changes.
    """
    df_idx = pd.DataFrame(
        subset_dict(
            input_dict=tort_index,
            keys=[
                "Origin",
                "Change",
            ],
        )
    )

    df_idx = calculate_index_factors(index=df_idx)

    pd.testing.assert_frame_equal(left=df_idx, right=df_tort_index)


def test_add_indexes(qtbot: QtBot, expected_loss: ExpectedLossWidget) -> None:
    """
    Attach the first sample index to the premium model via the inventory.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    expected_loss : ExpectedLossWidget
        Expected loss widget connected to the sample database.
    """

    def handle_dialog():
        dialog = QApplication.activeModalWidget()
        assert isinstance(dialog, IndexInventory)
        qtbot.addWidget(dialog)
        dialog.inventory_view.selectRow(0)
        qtbot.mouseClick(
            dialog.button_box.button(dialog.button_box.ok_button),
            Qt.MouseButton.LeftButton,
        )

    def close_stalled_dialog():
        dialog = QApplication.activeModalWidget()
        if dialog is not None:
            dialog.close()

    index_tab = expected_loss.main_tabs.widget(0)
    premium_indexes = index_tab.index_selector.premium_indexes

    # Bound the nested event loop if the OK button fails to close the dialog.
    timeout = QTimer()
    timeout.setSingleShot(True)
    timeout.timeout.connect(close_stalled_dialog)
    timeout.start(3000)
    try:
        QTimer.singleShot(0, handle_dialog)
        qtbot.mouseClick(
            premium_indexes.add_remove_btns.add_btn,
            Qt.MouseButton.LeftButton,
        )
        assert timeout.isActive(), "Index inventory did not close within 3 seconds"
    finally:
        timeout.stop()

    assert premium_indexes.model.rowCount() == 1
    assert str(premium_indexes.model.item(0).findex.id) == "1"
