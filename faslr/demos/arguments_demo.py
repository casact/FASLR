import sys

from PyQt6.QtWidgets import QApplication

from faslr.data import ImportArgumentsTab

app = QApplication(sys.argv)

arg_tab = ImportArgumentsTab()

arg_tab.show()

app.exec()
