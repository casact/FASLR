"""
Boilerplate code for writing demos.
"""

import sys

from PyQt6.QtWidgets import QApplication

from faslr.project import (
    ProjectModel,
    ProjectTreeView,
)

app = QApplication(sys.argv)

project_tree_view = ProjectTreeView()
project_model = ProjectModel()
project_tree_view.setModel(project_model)

project_tree_view.show()

app.exec()
