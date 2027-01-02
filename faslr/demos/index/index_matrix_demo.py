"""Display the factors that adjust each row year to each column year."""

import sys

from PyQt6.QtWidgets import QApplication

from faslr.index import (
    FIndex,
    IndexMatrixWidget,
)
from faslr.utilities.sample import (
    XYZ_RATE_CHANGES,
    XYZ_SAMPLE_YEARS,
)

index = FIndex(origin=XYZ_SAMPLE_YEARS, changes=XYZ_RATE_CHANGES)

app = QApplication(sys.argv)

index_matrix_widget = IndexMatrixWidget(matrix=index.matrix)
index_matrix_widget.setWindowTitle("Index Matrix Demo")

index_matrix_widget.show()

app.exec()
