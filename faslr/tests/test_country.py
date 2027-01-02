"""Check the standalone country summary."""

from pytestqt.qtbot import QtBot

from faslr.country import CountryTab


def test_country_tab(qtbot: QtBot) -> None:
    """
    Show the caller's country inside the information group.

    Parameters
    ----------
    qtbot : QtBot
        Manage the tab and its child widgets.
    """
    tab = CountryTab("Côte d’Ivoire")
    qtbot.addWidget(tab)
    tab.show()

    assert tab.country_meta.title() == "Info"
    assert tab.country_meta.isAncestorOf(tab.country_label)
    assert tab.country_label.isVisible()
    assert tab.country_label.text() == "Country Name: Côte d’Ivoire"
