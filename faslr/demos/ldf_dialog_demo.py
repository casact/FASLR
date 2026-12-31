import sys

from PyQt6.QtWidgets import QApplication

from faslr.factor import (
    CheckBoxStyle,
    LDFAverageBox,
)

app = QApplication(sys.argv)

box = LDFAverageBox()

app.setStyle(CheckBoxStyle())

box.show()

app.exec()
