"""
Demo for the About dialog box.
"""

import sys

from PyQt6.QtWidgets import QApplication

from faslr.about import AboutDialog

app = QApplication(sys.argv)

about = AboutDialog()

about.show()

app.exec()
