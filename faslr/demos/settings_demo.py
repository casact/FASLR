"""
Demo for settings dialog box.
"""

import sys

from PyQt6.QtWidgets import QApplication

from faslr.settings import SettingsDialog

app = QApplication(sys.argv)

settings = SettingsDialog()

settings.show()

app.exec()
