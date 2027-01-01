"""Check the behavior of the reserving engine dialog."""

from PyQt6.QtWidgets import (
    QRadioButton,
    QWidget,
)
from pytestqt.qtbot import QtBot

from faslr.engine import EngineDialog


def test_engine_dialog(qtbot: QtBot) -> None:
    """
    Verify the engine choices, exclusive selection and reset on reopening.

    Parameters
    ----------
    qtbot : QtBot
        Manage the lifetime of the parent and its dialogs.
    """
    parent = QWidget()
    qtbot.addWidget(parent)
    dialog = EngineDialog(parent)
    assert dialog.parent() is parent
    assert dialog.windowTitle() == "Select Reserving Engine"

    buttons = dialog.findChildren(QRadioButton)
    assert [button.text() for button in buttons] == [
        "chainladder-python",
        "chainladder-r",
        "trellis",
    ]
    assert not any(button.isChecked() for button in buttons)
    for choice in buttons:
        choice.click()
        assert [button for button in buttons if button.isChecked()] == [choice]

    dialog.close()
    reopened = EngineDialog(parent)
    assert not any(button.isChecked() for button in reopened.findChildren(QRadioButton))
