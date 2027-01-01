"""Reusable starting states for screenshot functions."""

from datetime import datetime
from tempfile import mkdtemp
from unittest.mock import patch
from uuid import UUID

from PyQt6.QtWidgets import (
    QFileDialog,
    QWidget,
)
from sqlalchemy import (
    create_engine,
    update,
)

from faslr import core
from faslr.__main__ import MainWindow
from faslr.data import (
    DataImportWizard,
    DataPane,
)
from faslr.methods.development import DevelopmentTab
from faslr.project import ProjectDialog
from faslr.schema import (
    Base,
    ProjectViewTable,
)
from faslr.utilities.sample import load_sample


def show_tool(window: MainWindow, tool: QWidget) -> None:
    """Display an analysis in the workspace alongside the project tree.

    :param window: Main window supplied by the scene renderer.
    :param tool: Analysis widget to add and select as the active tab.
    :rtype: None
    """
    tabs = window.analysis_pane
    tabs.addTab(tool, tool.windowTitle())
    tabs.setCurrentWidget(tool)


def project_tree(window: MainWindow) -> ProjectDialog:
    """Connect to a temporary database and fill in the New Project dialog.

    :param window: Main window supplied by the scene renderer.
    :return: Validated dialog ready to create the example auto project.
    :rtype: ProjectDialog
    """
    filename = f"{mkdtemp(dir='.')}/example.db"
    engine = create_engine(f"sqlite:///{filename}")
    try:
        Base.metadata.create_all(engine)
    finally:
        engine.dispose()
    core.set_db(filename)
    core.connection_established = True
    window.menu_bar.toggle_project_actions()
    dialog = ProjectDialog(window)
    dialog.country_edit.setText("USA")
    dialog.state_edit.setText("California")
    dialog.lob_edit.setText("Personal Auto BI")
    dialog.validate_input()
    return dialog


def workspace(window: MainWindow) -> None:
    """Create and select Personal Auto BI in the example project tree.

    :param window: Main window supplied by the scene renderer.
    :rtype: None
    """
    dialog = project_tree(window)
    # The project tree displays the UUIDs in its second column.
    with patch("faslr.project.uuid4", side_effect=(UUID(int=i) for i in range(1, 4))):
        dialog.make_project(window)
    tree = window.project_pane
    tree.expandAll()
    tree.resizeColumnToContents(0)
    tree.setCurrentIndex(window.project_model.item(0).child(0).child(0).index())
    tree.clearFocus()


def empty_views(window: MainWindow) -> DataPane:
    """Open the new project before any data has been imported.

    :param window: Main window supplied by the scene renderer.
    :return: Data pane for the selected project with an empty view list.
    :rtype: DataPane
    """
    workspace(window)
    tree = window.project_pane
    tree.process_double_click(tree.currentIndex())
    return window.analysis_pane.currentWidget()


def import_wizard(window: MainWindow) -> DataImportWizard:
    """Open a blank import wizard above the data pane.

    :param window: Main window supplied by the scene renderer.
    :return: Import dialog ready for file selection.
    :rtype: DataImportWizard
    """
    pane = empty_views(window)
    pane.start_wizard()
    window.resize(1400, 920)
    pane.wizard.resize(680, 630)
    return pane.wizard


def mapped_import(window: MainWindow) -> DataImportWizard:
    """Load the bundled CSV and select the paid and reported claims columns.

    :param window: Main window supplied by the scene renderer.
    :return: Import dialog with the sample columns mapped and ready to save.
    :rtype: DataImportWizard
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
    """Save the import with stable timestamps and reopen the project.

    :param window: Main window supplied by the scene renderer.
    :return: Reopened data pane listing the saved Auto BI view.
    :rtype: DataPane
    """
    wizard = mapped_import(window)
    wizard.tab_container.setCurrentIndex(1)
    wizard.accept_import()
    window.resize(1400, 740)
    fixed = datetime(2026, 12, 31, 12)
    engine = create_engine(f"sqlite:///{core.db}")
    try:
        with engine.begin() as conn:
            conn.execute(update(ProjectViewTable).values(created=fixed, modified=fixed))
    finally:
        engine.dispose()
    tree = window.project_pane
    window.remove_tab(window.analysis_pane.currentIndex())
    tree.process_double_click(tree.currentIndex())
    pane = window.analysis_pane.currentWidget()
    pane.data_view.resizeColumnsToContents()
    return pane


def development_fixture(window: MainWindow) -> DevelopmentTab:
    """Open the paid development table and make the factor columns readable.

    :param window: Main window supplied by the scene renderer.
    :return: Active development tab for the paid claims triangle.
    :rtype: DevelopmentTab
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
