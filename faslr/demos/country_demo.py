"""Display the country summary tab for the USA."""

import sys

from PyQt6.QtWidgets import QApplication

from faslr.country import CountryTab

app = QApplication(sys.argv)

widget = CountryTab(country="USA")

widget.show()

app.exec()
