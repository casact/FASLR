"""Display a country name in the standalone country demo."""

from PyQt6.QtWidgets import (
    QGroupBox,
    QLabel,
    QVBoxLayout,
    QWidget,
)


class CountryTab(QWidget):
    """
    Show the supplied country name in an Info group.

    Parameters
    ----------
    country : str
        Country name to display.

    Attributes
    ----------
    country_meta : QGroupBox
        Group containing the country information.
    country_label : QLabel
        Label showing the name supplied by the caller.
    """

    def __init__(
        self,
        country: str,
    ) -> None:
        """
        Build the country summary without opening a database.

        Parameters
        ----------
        country : str
            Country name to display.
        """
        super().__init__()
        layout = QVBoxLayout(self)
        self.country_meta = QGroupBox("Info")
        self.country_meta_layout = QVBoxLayout(self.country_meta)
        self.country_label = QLabel("Country Name: " + country)
        self.country_meta_layout.addWidget(self.country_label)
        layout.addWidget(self.country_meta)
