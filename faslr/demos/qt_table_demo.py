import sys

import numpy as np
import pandas as pd

from PyQt6.QtCore import (
    QAbstractTableModel,
    Qt
)

from PyQt6.QtWidgets import (
    QApplication,
    QTableView
)


class DemoModel(QAbstractTableModel):
    def __init__(self, df: pd.DataFrame):
        super().__init__()
        self._data = df

    def rowCount(self, parent=None):
        return self._data.shape[0]

    def columnCount(self, parent=None):
        return self._data.shape[1]

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            return str(self._data.iloc[index.row(), index.column()])

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self._data.columns[section])
            else:
                return str(self._data.index[section])


rng = np.random.default_rng(42)
df = pd.DataFrame(
    rng.integers(1000, 9999, size=(10, 6)),
    index=[f"AY {2015 + i}" for i in range(10)],
    columns=[f"Col {i + 1}" for i in range(6)],
)

app = QApplication(sys.argv)

view = QTableView()
view.setModel(DemoModel(df))
view.setWindowTitle("Qt Table Demo")
view.resize(600, 400)
view.show()

app.exec()
