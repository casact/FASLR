"""
Demo of Clark growth curve method.
"""

import sys

import chainladder as cl
from PyQt6.QtWidgets import QApplication

from faslr.demos.sample_db import set_sample_db
from faslr.methods.clark_ldf import ClarkLDFWidget

set_sample_db()

genins = cl.load_sample("genins")

genins.rename("columns", "Reported Claims")

app = QApplication(sys.argv)

widget = ClarkLDFWidget(triangle=genins)

widget.show()

app.exec()
