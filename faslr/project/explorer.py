"""Project explorer for standalone reserving segments and optional folders."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING

from PyQt6.QtCore import (
    QModelIndex,
    QPoint,
    Qt,
)
from PyQt6.QtGui import (
    QStandardItem,
    QStandardItemModel,
)
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMenu,
    QMessageBox,
    QStyle,
    QTreeView,
)
from sqlalchemy.exc import SQLAlchemyError

from faslr.data import DataPane
from faslr.project.item import ProjectItem
from faslr.project.manager import (
    ItemKind,
    ProjectManager,
)
from faslr.utilities import open_item_tab

if TYPE_CHECKING:
    from faslr.__main__ import MainWindow


class ProjectModel(QStandardItemModel):
    """Store stable IDs on the items, independently of their display paths."""

    def __init__(self) -> None:
        """Initialize an empty project tree and its lookup by item ID."""
        super().__init__()
        self.setHorizontalHeaderLabels(["Projects"])
        self.project_root = self.invisibleRootItem()
        self.manager: ProjectManager | None = None
        self.items: dict[int | str, ProjectItem] = {}

    def load(
        self,
        manager: ProjectManager,
    ) -> None:
        """
        Build the tree without assuming a parent precedes its children.

        Parameters
        ----------
        manager : ProjectManager
            Database supplying the folders and segments for this model.
        """
        folders, segments = manager.contents()
        items: dict[int | str, ProjectItem] = {}
        root = self.project_root
        style = QApplication.style()
        assert root is not None and style is not None
        for folder in folders:
            item = ProjectItem(folder.name, "folder", set_bold=True)
            item.setToolTip(folder.name)
            item.setIcon(style.standardIcon(QStyle.StandardPixmap.SP_DirIcon))
            item.setData(folder.folder_id)
            items[folder.folder_id] = item

        # Clear existing rows from the project tree model.
        self.removeRows(0, self.rowCount())
        self.manager = manager
        for folder in folders:
            parent = root if folder.parent_id is None else items[folder.parent_id]
            parent.appendRow(items[folder.folder_id])
        for segment in segments:
            item = ProjectItem(segment.name, "segment")
            item.setData(segment.segment_id)
            parent = root if segment.folder_id is None else items[segment.folder_id]
            parent.appendRow(item)
            item.setToolTip(f"{item.display_path()}\n{segment.segment_id}")
            items[segment.segment_id] = item
        self.items = items

    def folder_paths(
        self,
        exclude: ProjectItem | None = None,
    ) -> Iterator[tuple[str, int]]:
        """
        List destinations, omitting the folder being moved and its subtree.

        Parameters
        ----------
        exclude : ProjectItem or None, optional
            Folder whose subtree must be excluded. Omit to include all folders.

        Yields
        ------
        tuple[str, int]
            Each eligible folder path and its database ID.
        """

        def visit(
            parent: QStandardItem,
            path: str,
        ) -> Iterator[tuple[str, int]]:
            """
            Walk the child folders in display order.

            Parameters
            ----------
            parent : QStandardItem
                Tree item whose children to visit.
            path : str
                Display path prefix shared by the children.

            Yields
            ------
            tuple[str, int]
                Each eligible folder path and its database ID.
            """
            for row in range(parent.rowCount()):
                child = parent.child(row)
                if child is exclude or not isinstance(child, ProjectItem):
                    continue
                if child.segment_level == "folder":
                    label = path + child.text()
                    yield label, child.data()
                    yield from visit(child, label + " / ")

        if self.project_root is not None:
            yield from visit(self.project_root, "")


class ProjectDialog(QDialog):
    """Create, rename or move a segment or folder in a single transaction."""

    def __init__(
        self,
        parent: MainWindow | None = None,
        *,
        kind: ItemKind = "segment",
        item: ProjectItem | None = None,
        folder_id: int | None = None,
    ) -> None:
        """
        Prepare the name and destination controls for a new or existing item.

        Parameters
        ----------
        parent : MainWindow or None, optional
            Main window that owns the explorer.
        kind : str, optional
            Item type, defaulting to ``segment``. Use ``folder`` to edit folders.
        item : ProjectItem or None, optional
            Existing item to edit. Omit to create an item.
        folder_id : int or None, optional
            Initial folder for a new item. Existing items use their current parent.
        """
        super().__init__(parent)
        self.main_window = parent
        self.kind = kind
        self.item_id = item.data() if item else None
        if item:
            folder = item.parent()
            folder_id = folder.data() if folder else None
        self.setWindowTitle(("Edit " if item else "New ") + kind.title())
        self.name_edit = QLineEdit(item.text() if item else "")
        self.folder_combo = QComboBox()
        self.folder_combo.addItem("Top level", None)
        if parent:
            for label, key in parent.project_model.folder_paths(exclude=item):
                self.folder_combo.addItem(label, key)
        if folder_id is not None:
            self.folder_combo.setCurrentIndex(self.folder_combo.findData(folder_id))

        self.ok_button = QDialogButtonBox.StandardButton.Ok
        self.cancel_button = QDialogButtonBox.StandardButton.Cancel
        self.button_box = QDialogButtonBox(self.ok_button | self.cancel_button)
        submit = self.button_box.button(self.ok_button)
        assert submit is not None
        self.submit_button = submit
        submit.setText("Save" if item else "Create")
        submit.setEnabled(bool(self.name_edit.text().strip()))
        self.name_edit.textChanged.connect(
            lambda text: self.submit_button.setEnabled(bool(text.strip()))
        )
        self.button_box.accepted.connect(self.save)
        self.button_box.rejected.connect(self.reject)

        layout = QFormLayout(self)
        layout.addRow("&Name", self.name_edit)
        layout.addRow(
            "&Folder" if kind == "segment" else "&Parent folder", self.folder_combo
        )
        layout.addRow(self.button_box)
        self.setMinimumWidth(360)
        self.name_edit.selectAll()

    def save(self) -> None:
        """Refresh the explorer only after the database accepts the change."""
        if not self.main_window or not self.main_window.project_model.manager:
            return
        manager = self.main_window.project_model.manager
        try:
            key = manager.save(
                self.kind,
                self.name_edit.text(),
                self.folder_combo.currentData(),
                self.item_id,
            )
        except (ValueError, SQLAlchemyError) as error:
            QMessageBox.warning(self, self.windowTitle(), str(error))
            return
        self.main_window.project_pane.refresh(key)
        self.accept()


class ProjectTreeView(QTreeView):
    """Open segment data and organize the explorer through the context menu."""

    def __init__(
        self,
        parent: MainWindow | None = None,
    ) -> None:
        """
        Connect segment activation and the explorer context menu.

        Parameters
        ----------
        parent : MainWindow or None, optional
            Main window that owns the explorer.
        """
        super().__init__(parent)
        self.main_window = parent
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.activated.connect(self.open_segment)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_menu)

    def refresh(
        self,
        selected: int | str | None = None,
    ) -> None:
        """
        Keep tab names and selection in sync with moves and renames.

        Parameters
        ----------
        selected : int, str or None, optional
            Folder ID or segment UUID to reselect after reloading the tree.
        """
        model = self.model()
        if not isinstance(model, ProjectModel) or model.manager is None:
            return
        model.load(model.manager)
        self.expandAll()
        if selected is None:
            return
        item = model.items[selected]
        self.setCurrentIndex(item.index())
        if self.main_window is None:
            return
        tabs = self.main_window.analysis_pane
        for i in range(tabs.count()):
            widget = tabs.widget(i)
            if isinstance(widget, DataPane) and widget.project_id is not None:
                segment = model.items[widget.project_id]
                tabs.setTabText(i, segment.text())
                tabs.setTabToolTip(i, segment.display_path())

    def open_segment(
        self,
        index: QModelIndex,
    ) -> None:
        """
        Activate the existing data tab or open one for this segment.

        Parameters
        ----------
        index : QModelIndex
            Explorer row to open. Invalid indexes and folders are ignored.
        """
        model = self.model()
        if not isinstance(model, ProjectModel) or self.main_window is None:
            return
        item = model.itemFromIndex(index)
        if not isinstance(item, ProjectItem) or item.segment_level != "segment":
            return
        tabs = self.main_window.analysis_pane
        for i in range(tabs.count()):
            widget = tabs.widget(i)
            if isinstance(widget, DataPane) and widget.project_id == item.data():
                tabs.setCurrentIndex(i)
                return
        pane = DataPane(
            project_id=item.data(), main_window=self.main_window, parent=tabs
        )
        open_item_tab(title=item.text(), tab_widget=tabs, item_widget=pane)
        tabs.setTabToolTip(tabs.indexOf(pane), item.display_path())

    def show_menu(
        self,
        position: QPoint,
    ) -> None:
        """
        Use the clicked item, including empty space for root-level creation.

        Parameters
        ----------
        position : QPoint
            Click position in viewport coordinates.
        """
        model = self.model()
        if not isinstance(model, ProjectModel) or model.manager is None:
            return
        index = self.indexAt(position)
        self.setCurrentIndex(index)
        row = model.itemFromIndex(index)
        if row is not None and not isinstance(row, ProjectItem):
            return
        menu = QMenu(self)
        if row and row.segment_level == "segment":
            menu.addAction("Open", lambda: self.open_segment(index))
        else:
            folder_id = row.data() if row else None
            menu.addAction(
                "New Segment",
                lambda: ProjectDialog(self.main_window, folder_id=folder_id).exec(),
            )
            menu.addAction(
                "New Folder",
                lambda: ProjectDialog(
                    self.main_window, kind="folder", folder_id=folder_id
                ).exec(),
            )
        if row:
            item: ProjectItem = row
            menu.addSeparator()
            menu.addAction(
                "Rename or Move…",
                lambda: ProjectDialog(
                    self.main_window, kind=item.segment_level, item=item
                ).exec(),
            )
            menu.addAction("Delete…", lambda: self.delete_item(item))
        viewport = self.viewport()
        assert viewport is not None
        menu.exec(viewport.mapToGlobal(position))
        menu.deleteLater()

    def delete_item(
        self,
        item: ProjectItem,
    ) -> None:
        """
        Confirm deletion and protect nonempty folders and saved work.

        Parameters
        ----------
        item : ProjectItem
            Folder or segment selected for removal.
        """
        model = self.model()
        if (
            not isinstance(model, ProjectModel)
            or model.manager is None
            or self.main_window is None
        ):
            return
        key = item.data()
        tabs = self.main_window.analysis_pane
        if any(
            getattr(tabs.widget(i), "project_id", None) == key
            for i in range(tabs.count())
        ):
            QMessageBox.information(
                self, "Segment in use", "Close the segment tab before deleting it."
            )
            return
        if (
            QMessageBox.question(
                self,
                "Delete",
                f"Delete {item.segment_level} “{item.text()}”?",
                defaultButton=QMessageBox.StandardButton.No,
            )
            != QMessageBox.StandardButton.Yes
        ):
            return
        try:
            model.manager.delete(item.segment_level, key)
        except (ValueError, SQLAlchemyError) as error:
            QMessageBox.warning(self, "Cannot delete", str(error))
            return
        self.refresh()
