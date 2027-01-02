import sys

from PyQt6.QtWidgets import (
    QApplication,
    QTabWidget,
)

import faslr.database.core as core
from faslr.constants import DEFAULT_DIALOG_PATH
from faslr.data import DataPane

app = QApplication(sys.argv)

# main_window = MainWindow()
# main_window.db = DEFAULT_DIALOG_PATH + '/sample.db'

core.set_db(path=DEFAULT_DIALOG_PATH + "/sample.db")

parent_tab = QTabWidget()

data_pane = DataPane(parent=parent_tab)
data_pane.setWindowTitle("Project Data Views")

parent_tab.addTab(data_pane, "Data Pane")

parent_tab.show()

app.exec()
