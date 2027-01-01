"""Desktop workflows for flat segments, nested folders and data isolation."""

from pathlib import Path

import pytest
from PyQt6.QtCore import (
    QModelIndex,
    QPoint,
    QTimer,
)
from PyQt6.QtWidgets import (
    QApplication,
    QMessageBox,
)
from pytestqt.qtbot import QtBot
from sqlalchemy.orm import Session

import faslr.core as core
from faslr.__main__ import MainWindow
from faslr.connection import populate_project_tree
from faslr.project import ProjectDialog
from faslr.project.manager import (
    ItemKind,
    ProjectManager,
)
from faslr.schema import ProjectViewTable


@pytest.fixture()
def window(
    qtbot: QtBot,
    tmp_path: Path,
) -> MainWindow:
    """
    Open a blank database without touching the configured startup file.

    Parameters
    ----------
    qtbot : QtBot
        Tracks the window for cleanup after the test.
    tmp_path : pathlib.Path
        Temporary directory for the test database.

    Returns
    -------
    MainWindow
        Window connected to the empty project database.
    """
    main = MainWindow()
    qtbot.addWidget(main)
    assert not main.menu_bar.new_action.isEnabled()
    path = tmp_path / "projects.db"
    ProjectManager(path, create=True).engine.dispose()
    populate_project_tree(str(path), main)
    assert main.menu_bar.new_action.isEnabled()
    assert main.menu_bar.folder_action.isEnabled()
    return main


def submit(
    window: MainWindow,
    name: str,
    *,
    kind: ItemKind = "segment",
    folder_id: int | None = None,
) -> QModelIndex:
    """
    Submit the project dialog and check that the change was accepted.

    Parameters
    ----------
    window : MainWindow
        Application window connected to a temporary project database.
    name : str
        Name to enter in the dialog.
    kind : {"folder", "segment"}, optional
        Type of item to create. Defaults to a segment.
    folder_id : int or None, optional
        Destination folder ID. Omit to create the item at the root.

    Returns
    -------
    QModelIndex
        Explorer index selected after the dialog saves the item.
    """
    dialog = ProjectDialog(window, kind=kind, folder_id=folder_id)
    dialog.name_edit.setText(name)
    dialog.button_box.button(dialog.ok_button).click()
    assert dialog.result() == dialog.DialogCode.Accepted
    return window.project_pane.currentIndex()


def test_name_only(window: MainWindow) -> None:
    """
    Reject whitespace and persist an unfiled segment without any folders.

    Parameters
    ----------
    window : MainWindow
        Application window connected to a temporary project database.
    """
    dialog = ProjectDialog(window)
    dialog.name_edit.setText("   ")
    assert not dialog.button_box.button(dialog.ok_button).isEnabled()
    dialog.reject()
    assert window.project_model.rowCount() == 0
    index = submit(window, "  Auto BI  ")
    assert index.data() == "Auto BI"
    folders, segments = ProjectManager(window.db).contents()
    assert not folders
    assert len(segments) == 1
    assert segments[0].folder_id is None
    assert segments[0].segment_id == window.project_model.item(0).data()


def test_move_and_reopen(window: MainWindow) -> None:
    """
    Move into nested folders and back without changing identity or tab ownership.

    Parameters
    ----------
    window : MainWindow
        Application window connected to a temporary project database.
    """
    model = window.project_model
    tree = window.project_pane
    tabs = window.analysis_pane
    index = submit(window, "Auto")
    key = model.itemFromIndex(index).data()
    tree.activated.emit(index)
    data = tabs.currentWidget()
    assert data.project_id == key
    parent = submit(window, "West", kind="folder")
    parent_id = model.itemFromIndex(parent).data()
    child = submit(window, "Auto", kind="folder", folder_id=parent_id)
    child_id = model.itemFromIndex(child).data()
    editor = ProjectDialog(window, kind="folder", item=model.item(0))
    assert editor.folder_combo.count() == 1
    editor.reject()

    dialog = ProjectDialog(window, item=model.item(1))
    assert dialog.folder_combo.itemText(2) == "West / Auto"
    dialog.folder_combo.setCurrentIndex(2)
    dialog.name_edit.setText("Liability")
    dialog.save()
    assert tabs.tabText(tabs.currentIndex()) == "Liability"
    assert tabs.tabToolTip(tabs.currentIndex()) == "West / Auto / Liability"
    assert ProjectManager(window.db).contents()[1][0].folder_id == child_id

    populate_project_tree(window.db, window)
    assert tabs.indexOf(data) == -1
    item = model.item(0).child(0).child(0)
    assert item.data() == key
    dialog = ProjectDialog(window, item=item)
    assert dialog.folder_combo.currentData() == child_id
    dialog.folder_combo.setCurrentIndex(0)
    dialog.save()
    assert model.item(1).data() == key
    assert ProjectManager(window.db).contents()[1][0].folder_id is None


def test_views_are_isolated(window: MainWindow) -> None:
    """
    Same-named imports stay separate through moves, refresh and reconnection.

    Parameters
    ----------
    window : MainWindow
        Application window connected to a temporary project database.
    """
    model = window.project_model
    manager = model.manager
    first = manager.save("segment", "Auto")
    second = manager.save("segment", "Home")
    with Session(manager.engine) as session, session.begin():
        for owner in (first, second):
            session.add(
                ProjectViewTable(name="Paid", description=owner, project_id=owner)
            )
    folder = manager.save("folder", "Personal")
    manager.save("segment", "Auto", folder, first)
    populate_project_tree(window.db, window)
    tabs = window.analysis_pane
    tree = window.project_pane
    count = tabs.count()
    tree.activated.emit(model.index(0, 0))
    assert tabs.count() == count
    for item, owner in ((model.item(0).child(0), first), (model.item(1), second)):
        tree.activated.emit(item.index())
        data = tabs.currentWidget().data_model
        assert data.rowCount() == 1
        assert data.index(0, 2).data() == owner
        tree.activated.emit(item.index())
    assert tabs.count() == count + 2
    assert model.rowCount() == 2


def test_delete(
    window: MainWindow,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Deletion requires confirmation and only removes the selected empty item.

    Parameters
    ----------
    window : MainWindow
        Application window connected to a temporary project database.
    monkeypatch : pytest.MonkeyPatch
        Simulates declining and then confirming deletion.
    """
    index = submit(window, "Draft")
    item = window.project_model.itemFromIndex(index)
    for answer in (QMessageBox.StandardButton.No, QMessageBox.StandardButton.Yes):
        monkeypatch.setattr(QMessageBox, "question", lambda *args, **kwargs: answer)
        window.project_pane.delete_item(item)
        assert window.project_model.rowCount() == int(
            answer == QMessageBox.StandardButton.No
        )
    assert not ProjectManager(window.db).contents()[1]


def test_root_menu(window: MainWindow) -> None:
    """
    Allow creation from empty space in a newly connected explorer.

    Parameters
    ----------
    window : MainWindow
        Application window connected to a temporary project database.
    """

    def close_menu() -> None:
        """Verify the root creation actions and dismiss the popup menu."""
        menu = QApplication.activePopupWidget()
        assert [action.text() for action in menu.actions()] == [
            "New Segment",
            "New Folder",
        ]
        menu.close()

    QTimer.singleShot(0, close_menu)
    window.project_pane.show_menu(QPoint(0, 0))


def test_switch_database(
    window: MainWindow,
    tmp_path: Path,
) -> None:
    """
    A failed connection keeps the current tree. A successful switch clears its tabs.

    Parameters
    ----------
    window : MainWindow
        Application window connected to a temporary project database.
    tmp_path : pathlib.Path
        Directory for the alternate database files.
    """
    tabs = window.analysis_pane
    original = tabs.count()
    index = submit(window, "Auto")
    window.project_pane.activated.emit(index)
    assert tabs.count() == original + 1
    bad = tmp_path / "empty.db"
    bad.touch()
    with pytest.raises(ValueError):
        populate_project_tree(str(bad), window)
    assert window.project_model.item(0).text() == "Auto"
    assert tabs.count() == original + 1
    other = tmp_path / "other.db"
    ProjectManager(other, create=True).engine.dispose()
    populate_project_tree(str(other), window)
    assert window.project_model.rowCount() == 0
    assert tabs.count() == original
    assert core.db == str(other)
