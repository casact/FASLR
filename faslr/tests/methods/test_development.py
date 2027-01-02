import pytest
from PyQt6.QtCore import Qt
from pytestqt.qtbot import QtBot

from faslr.methods.development import DevelopmentTab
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


def test_open_ldf_average_box(qtbot: QtBot, development_tab: DevelopmentTab) -> None:
    """
    Test opening of LDF average dialog box.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    development_tab : DevelopmentTab
        Development tab with the sample claims triangle.
    """
    qtbot.mouseClick(development_tab.add_ldf_btn, Qt.MouseButton.LeftButton, delay=1)


def test_heatmap(development_tab: DevelopmentTab) -> None:
    """
    Test toggling of heatmap.

    Parameters
    ----------
    development_tab : DevelopmentTab
        Development tab with the sample claims triangle.
    """
    development_tab.check_heatmap.setChecked(True)

    development_tab.check_heatmap.setChecked(False)
