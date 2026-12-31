import sys

from PyQt6.QtWidgets import QApplication

from faslr.demos.sample_db import set_sample_db
from faslr.model import FModelIndex

set_sample_db()

app = QApplication(sys.argv)

widget = FModelIndex()

widget.setWindowTitle("Model Index Demo")

widget.show()

app.exec()
