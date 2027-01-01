"""Display the reserving engine choices available in the Tools menu."""

from PyQt6.QtWidgets import (
    QDialog,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)


class EngineDialog(QDialog):
    """
    Preview mutually exclusive reserving engine choices.

    The selection is local to the dialog. Calculations continue to use
    chainladder-python when another option is selected.
    """

    def __init__(
        self,
        parent: QWidget | None = None,
    ) -> None:
        """
        Create the dialog with no engine selected.

        Parameters
        ----------
        parent : QWidget or None, optional
            Widget that owns the dialog. The default creates a standalone window.
        """
        super().__init__(parent)
        self.setWindowTitle("Select Reserving Engine")
        layout = QVBoxLayout(self)
        for name in (
            "chainladder-python",
            "chainladder-r",
            "trellis",
        ):
            layout.addWidget(QRadioButton(name))
