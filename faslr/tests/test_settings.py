import configparser

import pytest
from pynput.keyboard import (
    Controller,
    Key,
)
from PyQt6.QtCore import (
    Qt,
    QTimer,
)
from PyQt6.QtWidgets import (
    QApplication,
    QDialogButtonBox,
)
from pytestqt.qtbot import QtBot

from faslr.__main__ import MainWindow
from faslr.constants import DEFAULT_DIALOG_PATH
from faslr.settings import (
    SettingsDialog,
    SettingsListModel,
)


@pytest.fixture()
def settings_dialog(qtbot: QtBot, setup_config: str) -> SettingsDialog:
    """
    Create a settings dialog with the temporary configuration.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    setup_config : pathlib.Path
        Fixture for the test config file.

    Yields
    ------
    SettingsDialog
        Settings dialog using the temporary configuration.
    """
    main_window = MainWindow()
    qtbot.addWidget(main_window)

    settings_dialog = SettingsDialog(
        config_path=setup_config, parent=main_window.menu_bar
    )

    yield settings_dialog


@pytest.fixture()
def settings_dialog_full(qtbot: QtBot, setup_config: str) -> SettingsDialog:
    """
    Create a settings dialog configured to open the sample database.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    setup_config : pathlib.Path
        Fixture for the test config file.

    Yields
    ------
    SettingsDialog
        Settings dialog with a startup database configured.
    """
    config = configparser.ConfigParser()
    config.read(setup_config)
    config.sections()
    config["STARTUP_CONNECTION"]["startup_db"] = DEFAULT_DIALOG_PATH + "/sample.db"
    with open(setup_config, "w") as configfile:
        config.write(configfile)

    main_window = MainWindow()
    qtbot.addWidget(main_window)

    settings_dialog = SettingsDialog(
        config_path=setup_config, parent=main_window.menu_bar
    )

    yield settings_dialog


def test_settings_list_model() -> None:
    """Test the settings list model and its methods."""
    settings_list_model = SettingsListModel()

    assert settings_list_model.rowCount() == 0


def test_settings_dialog(
    qtbot: QtBot, setup_config: str, settings_dialog: SettingsDialog
) -> None:
    """
    Test initialization of settings dialog box.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    setup_config : pathlib.Path
        The setup_config fixture - a starting config file.
    settings_dialog : SettingsDialog
        The settings_dialog fixture - a starting settings dialog box.
    """
    qtbot.addWidget(settings_dialog)

    idx = settings_dialog.list_pane.model().index(1)

    settings_dialog.update_config_layout(index=idx)


def test_settings_connection(
    qtbot: QtBot, setup_config: str, settings_dialog: SettingsDialog
) -> None:
    """
    Test connecting to a default database.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    setup_config : pathlib.Path
        The setup_config fixture - a starting config file.
    settings_dialog : SettingsDialog
        The settings_dialog fixture - a starting settings dialog box.
    """

    def handle_dialog():
        keyboard = Controller()

        dialog = QApplication.activeModalWidget()
        qtbot.addWidget(dialog)

        qtbot.waitUntil(callback=dialog.isVisible, timeout=5000)
        keyboard.type("sample.db")
        keyboard.press(Key.enter)
        keyboard.release(Key.enter)

    qtbot.addWidget(settings_dialog)

    QTimer.singleShot(500, handle_dialog)

    qtbot.mouseClick(settings_dialog.connect_button, Qt.MouseButton.LeftButton, delay=1)


def test_delete_configuration(
    qtbot: QtBot,
    settings_dialog: SettingsDialog,
) -> None:
    """
    Tests deleting (resetting) the configuration.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    settings_dialog : SettingsDialog
        The settings_dialog fixture - a starting settings dialog box.
    """
    qtbot.addWidget(settings_dialog)

    qtbot.mouseClick(
        settings_dialog.delete_configuration_button, Qt.MouseButton.LeftButton, delay=1
    )


def test_accept(qtbot: QtBot, settings_dialog: SettingsDialog) -> None:
    """
    Test pressing the OK button of the settings dialog.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    settings_dialog : SettingsDialog
        The settings_dialog fixture - a starting settings dialog box.
    """
    qtbot.addWidget(settings_dialog)

    qtbot.mouseClick(
        settings_dialog.button_box.button(QDialogButtonBox.StandardButton.Ok),
        Qt.MouseButton.LeftButton,
        delay=1,
    )


def test_reset_connection(qtbot: QtBot, settings_dialog_full: SettingsDialog) -> None:
    """
    Test resetting the connection.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    settings_dialog_full : SettingsDialog
        The settings_dialog fixture with the configuration pointing to an existing
        database.
    """
    qtbot.addWidget(settings_dialog_full)

    qtbot.mouseClick(
        settings_dialog_full.reset_connection_button, Qt.MouseButton.LeftButton, delay=1
    )
