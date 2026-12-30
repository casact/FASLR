"""
Demo of the IndexInventory widget.
"""

import sys

from PyQt6.QtWidgets import QApplication

from faslr.demos.sample_db import set_sample_db
from faslr.index import IndexInventory

set_sample_db()

app = QApplication(sys.argv)

widget = IndexInventory()

widget.show()

app.exec()
