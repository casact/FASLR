"""Reusable starting states for screenshot functions."""

from datetime import datetime
from tempfile import mkdtemp
from unittest.mock import patch

from PyQt6.QtWidgets import (
    QFileDialog,
    QWidget,
)
from sqlalchemy import update

from faslr.__main__ import MainWindow
from faslr.data import (
    DataImportWizard,
    DataPane,
)
from faslr.database.connection import populate_project_tree
from faslr.database.schema import ProjectViewTable
from faslr.methods.development import DevelopmentTab
from faslr.project.manager import ProjectManager
from faslr.utilities.sample import load_sample


def show_tool(window: MainWindow, tool: QWidget) -> None:
    """
    Display an analysis in the workspace alongside the project tree.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.
    tool : QWidget
        Analysis widget to add and select as the active tab.
    """
    tabs = window.analysis_pane
    tabs.addTab(tool, tool.windowTitle())
    tabs.setCurrentWidget(tool)


def project_tree(window: MainWindow) -> int:
    """
    Populate a fresh database in the renderer's temporary workspace.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    int
        Database ID of the California folder in the sample tree.
    """
    filename = f"{mkdtemp(dir='.')}/example.db"
    manager = ProjectManager(filename, create=True)
    personal = manager.save("folder", "Personal Lines")
    ca = manager.save("folder", "California", personal)
    tx = manager.save("folder", "Texas", personal)
    manager.save("segment", "Auto damage", ca)
    manager.save("segment", "Auto injury", tx)
    manager.save("segment", "Homeowners", tx)
    manager.save("segment", "Workers compensation")
    manager.engine.dispose()
    populate_project_tree(filename, window)
    return ca


def workspace(window: MainWindow) -> None:
    """
    Select Personal Auto BI in the example project tree.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.
    """
    ca = project_tree(window)
    segment = window.project_model.manager.save("segment", "Personal Auto BI", ca)
    window.project_pane.refresh(segment)
    window.project_pane.clearFocus()


def empty_views(window: MainWindow) -> DataPane:
    """
    Open the new segment before any data has been imported.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    DataPane
        Data pane for the selected segment with an empty view list.
    """
    workspace(window)
    tree = window.project_pane
    tree.open_segment(tree.currentIndex())
    return window.analysis_pane.currentWidget()


def import_wizard(window: MainWindow) -> DataImportWizard:
    """
    Open a blank import wizard above the data pane.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    DataImportWizard
        Import dialog ready for file selection.
    """
    pane = empty_views(window)
    pane.start_wizard()
    window.resize(1400, 920)
    pane.wizard.resize(680, 630)
    return pane.wizard


def mapped_import(window: MainWindow) -> DataImportWizard:
    """
    Load the bundled CSV and select the paid and reported claims columns.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    DataImportWizard
        Import dialog with the sample columns mapped and ready to save.
    """
    wizard = import_wizard(window)
    args = wizard.args_tab
    source = "faslr/samples/friedland_us_auto_steady_state.csv"
    with patch.object(QFileDialog, "getOpenFileName", return_value=(source, "CSV")):
        args.load_file()
    args.name_line.setText("Auto BI")
    args.desc_edit.setPlainText("Cumulative paid and reported claims")
    args.values_button.click()
    args.dropdowns["values_1"].setCurrentText("Paid Claims")
    args.dropdowns["values_2"].setCurrentText("Reported Claims")
    wizard.button_box.button(wizard.ok_btn).setFocus()
    return wizard


def saved_views(window: MainWindow) -> DataPane:
    """
    Save the import with stable timestamps and reopen the segment.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    DataPane
        Reopened data pane listing the saved Auto BI view.
    """
    wizard = mapped_import(window)
    pane = window.analysis_pane.currentWidget()
    wizard.tab_container.setCurrentIndex(1)
    wizard.accept_import()
    window.resize(1400, 740)
    fixed = datetime(2026, 12, 31, 12)
    with pane.manager.engine.begin() as conn:
        conn.execute(update(ProjectViewTable).values(created=fixed, modified=fixed))
    tree = window.project_pane
    window.remove_tab(window.analysis_pane.currentIndex())
    tree.open_segment(tree.currentIndex())
    pane = window.analysis_pane.currentWidget()
    pane.data_view.resizeColumnsToContents()
    return pane


def development_fixture(window: MainWindow) -> DevelopmentTab:
    """
    Open the paid development table and make the factor columns readable.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    DevelopmentTab
        Active development tab for the paid claims triangle.
    """
    workspace(window)
    development = DevelopmentTab(load_sample("us_industry_auto"), "Paid Claims")
    show_tool(window, development)
    view = development.factor_view
    view.resizeColumnsToContents()
    for column in range(view.model().columnCount()):
        view.setColumnWidth(column, max(68, view.columnWidth(column) + 6))
    window.resize(1400, 690)
    return development
