"""Base models for development factors and loss ratios."""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np
import pandas as pd
from PyQt6.QtCore import (
    QModelIndex,
    Qt,
)
from PyQt6.QtGui import (
    QKeyEvent,
    QKeySequence,
)
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QHBoxLayout,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from faslr.base_table import (
    FAbstractTableModel,
    FTableView,
)
from faslr.common.table import make_corner_button
from faslr.constants import (
    SelectAverageRole,
    UpdateIndexRole,
)
from faslr.model import FModelWidget
from faslr.model.average import FAverageBox

if TYPE_CHECKING:
    import typing
    from typing import (
        Any,
        Optional,
    )

    from pandas import DataFrame
    from PyQt6.QtCore import QAbstractItemModel


class FSelectionModel(FAbstractTableModel):
    """
    Base model for selecting development factors or loss ratios.

    Parameters
    ----------
    parent : FSelectionModelWidget, optional
        The containing widget that this model will be embedded in.
    data : DataFrame, optional
        A DataFrame consisting of the ratios to be selected, i.e., link ratios or loss
        ratios which will be averaged in various ways prior to selection. The
        application by default will take this data from the underlying database, but
        this argument will override that query.
    averages : DataFrame, optional
        A DataFrame containing metadata on average types, i.e., all-year straight,
        3-year volume-weighted, etc. The application by default will take this data from
        the underlying database, but this argument will override that query.
    """

    def __init__(
        self,
        parent: Optional[FSelectionModelWidget] = None,
        data: Optional[DataFrame] = None,
        averages: Optional[DataFrame] = None,
    ):
        super().__init__()

        # The containing widget, used to communicate with other parts of the greater loss model such as
        # indexation and summary exhibits.
        self.parent: FSelectionModelWidget = parent

        # List of any models that may depend on selections, i.e., IBNR summaries and related exhibits.
        self.downstream_models = []

        # Section containing
        if data is not None:
            self.df_ratio: DataFrame = data

            # Row containing the average types, initialized to None.
            self.average_frame: DataFrame | None = None

            # Row containing the selections, initialized first as a blank row.
            self.selected_ratios_row: DataFrame = self.blank_row.copy()

            # Contains the average types, e.g., 3-year volume weighted average.
            self.average_types = averages

            # Combine ratio, spacer rows, default averages, and selected ratios row into a single DataFrame for display.
            self.setData(index=QModelIndex(), value=None)

        else:
            self.df_ratio = pd.DataFrame()
            self._data = pd.DataFrame()

    def data(self, index: QModelIndex, role: int = ...) -> typing.Any:
        """
        Format a cell for the table view.

        Subclasses may customize the formatting of percentages and ratios.

        Parameters
        ----------
        index : QModelIndex
            The index containing the row and column position of the data element to be
            displayed.
        role : int, optional
            Usually set to Qt.ItemDataRole.DisplayRole.

        Returns
        -------
        str or None
            Formatted cell text, an empty string for missing data, or None for
            unsupported roles.
        """
        if role == Qt.ItemDataRole.DisplayRole:
            value = self._data.iloc[index.row(), index.column()]

            # If value is nan, display blank. Otherwise, display the string representation.
            if np.isnan(value):
                return ""
            else:
                return str(value)

    def headerData(
        self, p_int: int, qt_orientation: Qt.Orientation, role: int = None
    ) -> typing.Any:

        # section is the index of the column/row.
        if role == Qt.ItemDataRole.DisplayRole:
            if qt_orientation == Qt.Orientation.Horizontal:
                return str(self._data.columns[p_int])

            if qt_orientation == Qt.Orientation.Vertical:
                return str(self._data.index[p_int])

    def setData(self, index: QModelIndex, value: Any, role=...) -> bool:
        """
        Update the displayed data after an edit or a change in assumptions.

        Parameters
        ----------
        index : QModelIndex
            Model index associated with the edit.
        value : Any
            New value for the selected cell.
        role : int, optional
            Qt data role that determines how to process the value.

        Returns
        -------
        bool
            True after the model processes the edit.
        """
        if role == UpdateIndexRole:
            self.df_ratio = value

        # Calculate the ratio averages.
        self.average_frame = self.calculate_averages()

        # Create a spacer row.
        spacer_row = self.blank_row.copy()

        # Create a row for a section header.
        section_header_row = spacer_row.copy()
        section_header_row[self.df_ratio.index.name] = "Averages"
        section_header_row = section_header_row.set_index(self.df_ratio.index.name)

        # Create a row for the selected ratios.
        if role == SelectAverageRole:
            self.selected_ratios_row = value
        # Case when user makes a selection, fill the selected ratios row with the selection values.
        elif role == Qt.ItemDataRole.EditRole:
            self.selected_ratios_row.iloc[0, index.column()] = float(value)
            self.update_downstream_models()
        # If there's something already in the selection row, keep it.
        elif self.selected_ratios_row.notnull().sum(axis=1).squeeze():
            pass
        # Otherwise, use a blank row.
        else:
            self.selected_ratios_row = spacer_row.copy()
            self.selected_ratios_row[self.df_ratio.index.name] = "Selected Averages"
            self.selected_ratios_row = self.selected_ratios_row.set_index(
                self.df_ratio.index.name
            )

        # Combine ratios, averages and spacer rows into a single DataFrame.
        self._data = pd.concat(
            [
                self.df_ratio,
                spacer_row,
                section_header_row,
                self.average_frame,
                spacer_row,
                self.selected_ratios_row,
            ]
        )

        self.dataChanged.emit(index, index)
        self.layoutChanged.emit()

        return True

    def flags(self, index: QModelIndex) -> Qt.ItemFlag:
        """
        Allow manual edits in the selection row.

        Parameters
        ----------
        index : QModelIndex
            Model index of the affected cell.

        Returns
        -------
        Qt.ItemFlag
            Item flags controlling selection, editing and interaction.
        """
        if index.row() == self.selected_row_num:
            return (
                Qt.ItemFlag.ItemIsEditable
                | Qt.ItemFlag.ItemIsEnabled
                | Qt.ItemFlag.ItemIsSelectable
            )
        else:
            return Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable

    def calculate_averages(self) -> DataFrame:
        """
        Calculate one row per selected averaging method.

        Returns
        -------
        DataFrame
            Average ratios for the selected methods and periods.
        """
        average_frame = pd.DataFrame()

        for i in range(self.num_average_types):
            # For each average, extract the metadata.
            average_name = self.included_averages["Label"].iloc[i]
            average_years = int(self.included_averages["Number of Years"].iloc[i])
            average_type = self.included_averages["Type"].iloc[i]

            # Use the metadata as inputs to calculate the specific type of average.
            average_row: DataFrame = self.calculate_average(
                average_name=average_name,
                average_years=average_years,
                average_type=average_type,
            )

            # Initialize the DataFrame containing the averages to the first result, and then append with the rest.
            if i == 0:
                average_frame = average_row
            else:
                average_frame = pd.concat(
                    [
                        average_frame,
                        average_row,
                    ]
                )

        return average_frame

    def calculate_average(
        self, average_name: str, average_years: int, average_type: str
    ) -> DataFrame:
        """
        Calculate one set of averages over the selected years.

        Parameters
        ----------
        average_name : str
            The display name for the average, i.e., the human-readable label that might
            contain whitespace.
        average_years : int
            The number of years to average across.
        average_type : str
            The type of average, i.e., the machine-readable name with no whitespace and
            used for calculation and not display.

        Returns
        -------
        DataFrame
            One row of ratios for the requested average.
        """
        averages = []
        if average_type == "Straight":
            for col in self.df_ratio.columns:
                col_average = self.df_ratio[col].tail(average_years).mean()
                averages += [col_average]
        elif average_type == "Medial":
            # Straight average excluding the high and low values.
            for col in self.df_ratio.columns:
                ratios = list(self.df_ratio[col].tail(average_years))
                ratios.sort()
                ratios = ratios[1:-1]
                col_average = np.mean(ratios)
                averages += [col_average]
        dict_avg = {col: [avg] for col, avg in zip(self.df_ratio.columns, averages)}
        dict_avg[self.df_ratio.index.name] = [average_name]

        df_avg = pd.DataFrame(data=dict_avg)
        df_avg = df_avg.set_index(self.df_ratio.index.name)

        return df_avg

    def select_average_row(self, index: QModelIndex) -> None:
        """
        Select development factors or loss ratios from an average row.

        Parameters
        ----------
        index : QModelIndex
            The index representing the place where the user double-clicks the vertical
            header. Used to identify the row to be the selected average.
        """
        # If double-clicked row is not in the included averages, do nothing.
        if index.row() not in self.included_averages_rows:
            return None

        selected_ratios_row = self.selected_ratios_row.copy()
        selected_ratios_row.iloc[[0]] = self._data.iloc[
            [index.row()], 0 : self.df_ratio.shape[1]
        ]

        self.setData(index=index, value=selected_ratios_row, role=SelectAverageRole)

        # If paired with a loss model, update the IBNR tab.
        if self.parent:
            self.update_downstream_models()

        return None

    def add_downstream_model(self, model: FAbstractTableModel) -> None:
        """
        Register a model to refresh when selections change.

        Parameters
        ----------
        model : FAbstractTableModel
            Model to update when the selection changes.
        """
        self.downstream_models += [model]

    def update_downstream_models(self) -> None:
        """Refresh the linked IBNR summary after a selection changes."""
        for model in self.downstream_models:
            model.setData(
                index=QModelIndex(), role=Qt.ItemDataRole.EditRole, value=None
            )

    @property
    def n_ratio_rows(self) -> int:
        """
        Count the rows of link ratios or loss ratios.

        Returns
        -------
        int
            Number of rows in the ratio table.
        """
        return self.df_ratio.shape[0]

    @property
    def ratio_spacer_row_num(self) -> int:
        """
        Locate the spacer between ratios and averages.

        Returns
        -------
        int
            Row index of the spacer immediately after the ratios.
        """
        return self.n_ratio_rows

    @property
    def selected_row_num(self) -> int:
        """
        Locate the row of selected ratios.

        Returns
        -------
        int
            Row index of the selected ratios.
        """
        # Number of ratios + spacer row + average header row + number of average types + spacer row.
        return self.n_ratio_rows + 2 + self.average_frame.shape[0] + 1

    @property
    def included_averages(self) -> DataFrame | None:
        """
        Return the average definitions included in the model.

        Returns
        -------
        DataFrame | None
            Average definitions marked for inclusion.
        """
        if self.average_types is not None:
            return self.average_types[self.average_types["Selected"].eq(True)].copy()
        else:
            return None

    @property
    def included_averages_rows(self) -> range:
        """
        Range of row positions spanning the included averages.

        Returns
        -------
        range
            Row positions occupied by the included averages.
        """
        lower = self.n_ratio_rows + 2
        upper = lower + self.num_average_types

        return range(lower, upper)

    @property
    def num_average_types(self) -> int:
        """
        Returns the number of average types included in the model.

        Returns
        -------
        int
            Number of included averaging methods.
        """
        return self.included_averages.shape[0]

    @property
    def blank_row(self) -> DataFrame:
        """
        Create a blank row aligned with the ratio columns.

        Returns
        -------
        DataFrame
            One empty row with the same columns as the ratio table.
        """
        blank_data = {"": [np.nan] * len(self.df_ratio.columns)}

        blank_row = pd.DataFrame.from_dict(
            blank_data, orient="index", columns=self.df_ratio.columns
        )

        return blank_row

    def update_indexes(self, indexes, prem_loss) -> ...:
        """
        Define how a model accepts updated premium or loss indexes.

        Parameters
        ----------
        indexes : list
            Indexes to apply to the model.
        prem_loss : {'premium', 'loss'}
            Whether the indexes apply to premiums or losses.
        """
        ...


class FSelectionModelWidget(QWidget):
    """
    Containing widget of the FSelectionModelClass.

    Parameters
    ----------
    parent : FModelWidget, optional
        The containing general model.
    data : DataFrame, optional
        A DataFrame consisting of the ratios to be selected, i.e., link ratios or loss
        ratios which will be averaged in various ways prior to selection. The
        application by default will take this data from the underlying database, but
        this argument will override that query.
    averages : DataFrame, optional
        A DataFrame containing metadata on average types, i.e., all-year straight,
        3-year volume-weighted, etc. The application by default will take this data from
        the underlying database, but this argument will override that query.
    window_title : str, optional
        The window title of the widget, when used in demo or standalone mode.
    """

    def __init__(
        self,
        parent: Optional[FModelWidget] = None,
        data: Optional[DataFrame] = None,
        averages: Optional[DataFrame] = None,
        window_title: Optional[str] = None,
    ):
        super().__init__()

        self.parent: FModelWidget = parent

        if window_title:
            self.setWindowTitle(window_title)

        self.layout = QVBoxLayout()

        # If selection model and view has already been subclass, skip, otherwise use base classes.
        if not (
            hasattr(self, "selection_model") and hasattr(self, "selection_model_view")
        ):
            self.selection_model = FSelectionModel(
                data=data, averages=averages, parent=self
            )
            self.selection_model_view = FModelView(parent=self)

        self.selection_model_view.setModel(self.selection_model)

        # Container widget for upper-right hand tools (add average button, etc.).
        self.toolbox = FSelectionModelToolbox(parent=self, averages=averages)

        self.layout.addWidget(self.toolbox, alignment=Qt.AlignmentFlag.AlignRight)

        self.layout.addWidget(self.selection_model_view)

        self.setLayout(self.layout)


class FSelectionModelToolbox(QWidget):
    """
    Controls for selecting averages and displaying a heatmap above the table.

    Parameters
    ----------
    parent : FSelectionModelWidget
        The parent widget containing the selection model.
    averages : DataFrame
        A DataFrame containing metadata on average types, i.e., all-year straight,
        3-year volume-weighted, etc. The application by default will take this data from
        the underlying database, but this argument will override that query.
    """

    def __init__(self, parent: FSelectionModelWidget, averages: DataFrame):
        super().__init__()
        self.parent: FSelectionModelWidget = parent

        self.check_heatmap = QCheckBox(text="Heatmap")
        self.add_average_button = QPushButton("Available Averages")
        self.add_average_button.setFixedWidth(
            self.add_average_button.sizeHint().width()
        )

        self.add_average_button.setContentsMargins(2, 2, 2, 2)

        self.layout = QHBoxLayout()
        self.setLayout(self.layout)

        self.setContentsMargins(0, 0, 0, 0)

        # Dialog box that pops up when you click the add average button.
        self.average_box = FAverageBox(parent=self, data=averages)

        self.layout.addWidget(self.check_heatmap)
        self.layout.addWidget(self.add_average_button)

        # self.check_heatmap.stateChanged.connext(self.toggle_heatmap)
        self.add_average_button.clicked.connect(self.open_average_box)  # noqa

    def open_average_box(self) -> None:
        """Open the dialog for choosing averages."""
        self.average_box.show()

    # def toggle_heatmap(self):
    #
    #     selection_model: FSelectionModel = self.parent.selection_model
    #
    #     if self.check_heatmap.isChecked():
    #         selection_model.heatmap_frame = parse_styler(
    #             selection_model.df_ratio,
    #             cmap="coolwarm"
    #         )
    #         selection_model.layoutChanged.emit() # noqa
    #     else:
    #         selection_model.layoutChanged.emit() # noqa


class FModelView(FTableView):
    """
    Table of ratios and averages available for selection.

    Parameters
    ----------
    parent : FSelectionModelWidget
        The widget containing the selection model.
    """

    def __init__(self, parent: FSelectionModelWidget):
        super().__init__()
        self.parent = parent
        self.corner_btn = make_corner_button(parent=self)

        self.verticalHeader().sectionDoubleClicked.connect(
            self.vertical_header_double_click
        )

        self.verticalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)

    def keyPressEvent(self, e: QKeyEvent) -> None:
        """
        Handle keyboard shortcuts in the table.

        Parameters
        ----------
        e : QKeyEvent
            Key event sent to the table view.
        """
        # Paste a value from the clipboard to multiple selected cells.
        clipboard = QApplication.clipboard()
        if e.matches(QKeySequence.StandardKey.Paste):
            value = clipboard.text()
            model: QAbstractItemModel = self.model()
            for index in self.selectedIndexes():
                model.setData(index=index, value=value, role=Qt.ItemDataRole.EditRole)

    def vertical_header_double_click(self):
        """Process a double click on the vertical header."""
        # When the user double-clicks the vertical header to make a selection,
        # Execute the handling of that selection.
        selection = self.selectedIndexes()

        index = selection[0]
        self.parent.selection_model.select_average_row(index=index)
