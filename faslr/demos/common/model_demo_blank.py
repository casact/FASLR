"""
Demo for base model class.
"""

import sys

from PyQt6.QtWidgets import QApplication

from faslr.common.model import FSelectionModelWidget
from faslr.demos.sample_db import set_sample_db

set_sample_db()


app = QApplication(sys.argv)

model = FSelectionModelWidget()

model.show()

app.exec()
