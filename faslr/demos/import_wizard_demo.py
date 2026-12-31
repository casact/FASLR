import sys

from PyQt6.QtWidgets import QApplication

from faslr.data import DataImportWizard

app = QApplication(sys.argv)

wizard = DataImportWizard()
wizard.setWindowTitle("Import Wizard")

wizard.show()

app.exec()
