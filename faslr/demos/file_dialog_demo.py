"""Open the Qt save dialog independently of the connection dialog."""

import sys

from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
)

app = QApplication(sys.argv)

dialog = QFileDialog()
dialog.getSaveFileName()
# dialog.show()

app.exec()
