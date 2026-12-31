"""
Boilerplate code for writing demos.
"""

import sys

from PyQt6.QtWidgets import QApplication

from faslr.demos.sample_db import set_sample_db

set_sample_db()

app = QApplication(sys.argv)

# widget = ...

# widget.show()

app.exec()
