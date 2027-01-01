"""
Boilerplate code for writing demos.
"""

import sys

from PyQt6.QtWidgets import QApplication

from faslr.project import ProjectDialog

app = QApplication(sys.argv)

project_dialog = ProjectDialog()

project_dialog.show()

app.exec()
