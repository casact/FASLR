from types import ModuleType

import pytest
from pynput.keyboard import (
    Controller,
    Key,
)
from PyQt6.QtCore import (
    QPoint,
    Qt,
    QTimer,
)
from PyQt6.QtWidgets import (
    QApplication,
    QTabWidget,
)
from pytestqt.qtbot import QtBot

import faslr.database.core as core
from faslr.__main__ import MainWindow
from faslr.data import (
    DataImportWizard,
    DataPane,
)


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
def data_pane(qtbot: QtBot, f_core) -> DataPane:
    """
    Fixture to initialize a standalone DataPane, not attached to the main window.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    f_core : module
        FASLR core module connected to the test database.

    Yields
    ------
    DataPane
        Standalone data pane for the duration of the test.
    """
    data_pane = DataPane()
    qtbot.addWidget(data_pane)

    yield data_pane


@pytest.fixture()
def data_pane_w_main(
    qtbot: QtBot, f_core
) -> [
    DataPane,
    QTabWidget,
]:
    """
    Fixture to initialize a DataPane attached to a MainWindow.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    f_core : module
        FASLR core module connected to the test database.

    Yields
    ------
    tuple[DataPane, QTabWidget]
        Data pane and its containing tab widget.
    """
    main_window = MainWindow()
    qtbot.addWidget(main_window)

    parent_tab = main_window.analysis_pane
    qtbot.addWidget(parent_tab)

    data_pane = DataPane(parent=parent_tab, main_window=main_window)

    qtbot.addWidget(data_pane)

    parent_tab.addTab(data_pane, "Data Pane")

    yield data_pane, parent_tab


@pytest.fixture()
def us_auto_loaded(
    qtbot: QtBot, f_core, data_pane_w_main: DataPane
) -> [
    DataPane,
    DataImportWizard,
]:
    """
    Load the steady-state auto preview without saving it to the database.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    f_core : module
        FASLR core module connected to the test database.
    data_pane_w_main : tuple[DataPane, QTabWidget]
        Data pane and the tab widget containing it.

    Yields
    ------
    tuple[DataPane, DataImportWizard]
        Data pane and the open import wizard with the auto data loaded.
    """
    data_pane, parent_tab = data_pane_w_main

    parent_tab.show()
    qtbot.wait_for_window_shown(parent_tab)

    # Simulate opening and closing of data pane.

    def import_handler() -> None:
        keyboard = Controller()

        dialog = QApplication.activeModalWidget()
        qtbot.addWidget(dialog)

        qtbot.waitUntil(callback=dialog.isVisible, timeout=5000)

        keyboard.type("friedland_us_auto_steady_state.csv")
        keyboard.press(Key.enter)
        keyboard.release(Key.enter)

    qtbot.mouseClick(data_pane.upload_btn, Qt.MouseButton.LeftButton, delay=1)

    wizard = data_pane.wizard
    qtbot.addWidget(wizard)

    QTimer.singleShot(500, import_handler)

    qtbot.mouseClick(wizard.args_tab.upload_btn, Qt.MouseButton.LeftButton, delay=1)

    yield data_pane, wizard


def test_data_pane_w_reject(qtbot: QtBot, data_pane: DataPane) -> None:
    """
    Test to initialize a data pane and wizard, but we cancel the import.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    data_pane : DataPane
        Standalone data pane for the import test.
    """
    data_pane.show()

    qtbot.mouseClick(data_pane.upload_btn, Qt.MouseButton.LeftButton)
    dialog = data_pane.wizard
    qtbot.waitUntil(dialog.isVisible)
    dialog.tab_container.setCurrentIndex(1)
    dialog.tab_container.setCurrentIndex(0)
    qtbot.mouseClick(
        dialog.button_box.button(dialog.cancel_btn), Qt.MouseButton.LeftButton
    )
    assert not dialog.isVisible()
    assert data_pane.data_model.rowCount() == 1
    data_pane.close()


def test_data_pane_w_accept(
    qtbot: QtBot,
    f_core: ModuleType,
    us_auto_loaded: tuple[DataPane, DataImportWizard],
) -> None:
    """
    Tests loading sample data into the database.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    f_core : module
        FASLR core module connected to the test database.
    us_auto_loaded : tuple[DataPane, DataImportWizard]
        The us_auto_loaded_fixture.
    """
    data_pane, wizard = us_auto_loaded

    # Trigger the triangle preview.
    wizard.tab_container.setCurrentIndex(1)

    # Return to arguments tab and click OK.
    wizard.tab_container.setCurrentIndex(0)

    qtbot.mouseClick(
        wizard.button_box.button(wizard.ok_btn), Qt.MouseButton.LeftButton, delay=1
    )

    reopened = DataPane(project_id=data_pane.project_id)
    qtbot.addWidget(reopened)
    assert reopened.data_model.rowCount() == 2


def test_data_pane_w_no_name(qtbot: QtBot, data_pane: DataPane) -> None:
    """
    Cancel the file chooser after opening the import wizard.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    data_pane : DataPane
        Standalone data pane for the import test.
    """
    data_pane.show()

    # Simulate opening and closing of data pane.

    def import_handler() -> None:
        keyboard = Controller()

        dialog = QApplication.activeModalWidget()
        qtbot.addWidget(dialog)

        qtbot.waitUntil(callback=dialog.isVisible, timeout=5000)

        # Hit escape to cancel the upload.
        keyboard.press(Key.esc)
        keyboard.release(Key.esc)
        keyboard.press(Key.esc)
        keyboard.release(Key.esc)

    qtbot.mouseClick(data_pane.upload_btn, Qt.MouseButton.LeftButton, delay=1)

    wizard = data_pane.wizard
    qtbot.addWidget(wizard)

    QTimer.singleShot(500, import_handler)

    qtbot.mouseClick(wizard.args_tab.upload_btn, Qt.MouseButton.LeftButton, delay=1)


def test_clear_contents(
    qtbot: QtBot,
    us_auto_loaded: [
        DataPane,
        DataImportWizard,
    ],
) -> None:
    """
    Clear the import arguments and triangle preview.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    us_auto_loaded : tuple[DataPane, DataImportWizard]
        Data pane and import wizard with the sample auto data loaded.
    """
    data_pane, wizard = us_auto_loaded

    # Trigger the triangle preview. We need the preview populated so we can clear it.
    wizard.tab_container.setCurrentIndex(1)
    wizard.tab_container.setCurrentIndex(0)

    # Add a triangle column, we want to test removing it.
    qtbot.mouseClick(wizard.args_tab.values_button, Qt.MouseButton.LeftButton, delay=1)

    # Hit the reset button.
    qtbot.mouseClick(wizard.args_tab.reset_btn, Qt.MouseButton.LeftButton, delay=1)

    # Trigger the triangle preview to make sure it's clear.
    wizard.tab_container.setCurrentIndex(1)
    wizard.tab_container.setCurrentIndex(0)


def test_cumulative_checked(
    us_auto_loaded: [
        DataPane,
        DataImportWizard,
    ],
) -> None:
    """
    Test triangle preview features when incremental radio button is checked.

    Parameters
    ----------
    us_auto_loaded : tuple[DataPane, DataImportWizard]
        Data pane and import wizard with the sample auto data loaded.
    """
    data_pane, wizard = us_auto_loaded

    # Toggle the incremental radio button.
    wizard.args_tab.incremental_btn.setChecked(True)

    # Trigger the triangle preview.
    wizard.tab_container.setCurrentIndex(1)


def test_data_view_w_model(qtbot: QtBot, f_core) -> None:
    """
    Test handling the context menu on the DataPane.

    Parameters
    ----------
    qtbot : QtBot
        Qt test fixture for widget interaction and cleanup.
    f_core : module
        FASLR core module connected to the test database.
    """
    parent_tab = QTabWidget()

    data_pane = DataPane(parent=parent_tab)

    qtbot.addWidget(data_pane)

    parent_tab.addTab(data_pane, "Data Pane")

    parent_tab.show()
    qtbot.wait_for_window_shown(parent_tab)

    idx = data_pane.data_model.index(0, 0)
    test_item = data_pane.data_model.data(index=idx, role=Qt.ItemDataRole.DisplayRole)

    assert test_item == "1"

    # Simulate double-clicking on a data view and opening a triangle preview.

    def handle_menu() -> None:
        """Simulate closing the menu."""
        keyboard = Controller()

        # Refers to the active context menu.
        menu = QApplication.activePopupWidget()
        qtbot.addWidget(menu)

        # Simulate the escape key to exit the menu.
        keyboard.press(Key.esc)
        keyboard.release(Key.esc)

    QTimer.singleShot(1000, handle_menu)

    position = QPoint(0, 0)

    data_pane.data_view.customContextMenuRequested.emit(position)

    data_pane.data_view.doubleClicked.emit(idx)
