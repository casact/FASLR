import sys

from PyQt6.QtWidgets import QApplication

from faslr.demos.sample_db import set_sample_db
from faslr.methods import ExpectedLossWidget

set_sample_db()

app = QApplication(sys.argv)

widget = ExpectedLossWidget()

widget.show()

app.exec()
