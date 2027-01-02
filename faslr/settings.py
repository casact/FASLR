"""Module containing classes pertaining to application settings."""

from __future__ import annotations

import configparser
import logging
import os
from typing import (
    TYPE_CHECKING,
    Any,
)

from PyQt6.QtCore import (
    QAbstractListModel,
    QCoreApplication,
    QModelIndex,
    Qt,
)
from PyQt6.QtGui import (
    QCloseEvent,
    QGuiApplication,
)
from PyQt6.QtWidgets import (
    QButtonGroup,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListView,
    QPushButton,
    QRadioButton,
    QSplitter,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from faslr.constants import (
    CONFIG_PATH,
    DEFAULT_DIALOG_PATH,
    QT_FILEPATH_OPTION,
    SETTINGS_LIST,
)

if TYPE_CHECKING:  # pragma no coverage
    from faslr.menu import MainMenuBar


class SettingsListModel(QAbstractListModel):
    """A list of settings categories for the left pane."""

    def __init__(self, setting_items: list = None):
        super(SettingsListModel, self).__init__()
        self.setting_items = setting_items or []

    def data(self, index: QModelIndex, role: Qt.ItemDataRole = None) -> Any:

        if role == Qt.ItemDataRole.DisplayRole:
            return self.setting_items[index.row()]
        else:
            return None

    def rowCount(self, parent: QModelIndex = None) -> int:

        return len(self.setting_items)


class SettingsDialog(QDialog):
    """A settings dialog with categories on the left and options on the right."""

    def __init__(
        self,
        parent: MainMenuBar = None,
        config_path: str = CONFIG_PATH,
    ):
        super().__init__(parent)

        logging.info("Settings window initialized.")

        self.config_path = config_path
        self.config = configparser.ConfigParser()
        self.config.read(self.config_path)
        self.config.sections()
        self.startup_db = self.config["STARTUP_CONNECTION"]["startup_db"]

        self.resize(1000, 700)

        self.setWindowTitle("Settings")

        self.connect_button = QPushButton("Add Connection")
        self.delete_configuration_button = QPushButton("Delete Configuration")
        self.reset_connection_button = QPushButton("Reset Connection")

        self.layout = QVBoxLayout()

        button_layout = QDialogButtonBox.StandardButton.Ok
        self.button_box = QDialogButtonBox(button_layout)

        self.button_box.accepted.connect(self.accept)  # noqa

        self.list_pane = QListView()

        self.list_model = SettingsListModel(setting_items=SETTINGS_LIST)

        self.db_label = QLabel()

        self.list_pane.setModel(self.list_model)
        self.configuration_layout = QStackedWidget()
        self.startup_connected_container = QWidget()
        self.startup_unconnected_container = QWidget()
        self.user_container = QWidget()
        self.plot_container = QWidget()
        self.display_container = QWidget()

        self.startup_unconnected_layout()
        self.startup_connected_layout()
        self.user_layout()
        self.plot_layout()
        self.display_layout()

        for widget in [
            self.startup_connected_container,
            self.startup_unconnected_container,
            self.user_container,
            self.plot_container,
            self.display_container,
        ]:
            self.configuration_layout.addWidget(widget)

        self.configuration_layout.setCurrentIndex(0)
        self.list_pane.setCurrentIndex(self.list_model.index(0))
        self.update_config_layout(self.list_pane.currentIndex())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self.list_pane)
        splitter.addWidget(self.configuration_layout)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes(
            [
                250,
                150,
            ]
        )

        self.layout.addWidget(splitter)
        self.layout.addWidget(self.button_box)
        self.setLayout(self.layout)

        # noinspection PyUnresolvedReferences
        self.list_pane.clicked.connect(self.update_config_layout)

    def update_config_layout(self, index: QModelIndex) -> None:
        """
        Display the options for the selected settings category.

        Parameters
        ----------
        index : QModelIndex
            Selected entry in the settings list.
        """
        if index.data() == "Startup":
            print(self.startup_db)
            if self.startup_db == "None":
                self.configuration_layout.setCurrentIndex(0)
            else:
                self.db_label.setText(self.startup_db)
                self.configuration_layout.setCurrentIndex(1)
        elif index.data() == "User":
            self.configuration_layout.setCurrentIndex(2)
        elif index.data() == "Plots":
            self.configuration_layout.setCurrentIndex(3)
        elif index.data() == "Display":
            self.configuration_layout.setCurrentIndex(4)

    def startup_unconnected_layout(self) -> None:
        """Show the startup connection options when no database is configured."""
        layout = QVBoxLayout()
        label = QLabel("Upon startup, connect to: ")
        layout.addWidget(label)
        layout.addWidget(self.connect_button)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        # noinspection PyUnresolvedReferences
        self.connect_button.clicked.connect(self.set_connection)
        self.startup_connected_container.setLayout(layout)

    def startup_connected_layout(self) -> None:
        """Show the database configured to open at startup."""
        layout = QVBoxLayout()
        label = QLabel("Upon startup, connect to: ")

        layout.addWidget(label)
        layout.addWidget(self.db_label)
        layout.addWidget(self.reset_connection_button)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        # noinspection PyUnresolvedReferences
        self.reset_connection_button.clicked.connect(self.reset_connection)
        self.startup_unconnected_container.setLayout(layout)

    def user_layout(self):
        layout = QVBoxLayout()

        self.delete_configuration_button.setStatusTip(
            "Delete the user config file and quit the application."
        )
        layout.addWidget(self.delete_configuration_button)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        # noinspection PyUnresolvedReferences
        self.delete_configuration_button.clicked.connect(self.delete_configuration)
        self.user_container.setLayout(layout)

    def plot_layout(self) -> None:

        layout = QVBoxLayout()
        button_layout = QVBoxLayout()

        plot_button_group = QButtonGroup()
        plot_groupbox = QGroupBox("Plotting Style")

        layout.addWidget(plot_groupbox)
        plot_groupbox.setLayout(button_layout)
        layout.addStretch()

        regular_radio_button = QRadioButton("Regular")
        xkcd_radio_button = QRadioButton("xkcd")

        for button in [
            regular_radio_button,
            xkcd_radio_button,
        ]:
            plot_button_group.addButton(button)
            button_layout.addWidget(button)
        button_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.plot_container.setLayout(layout)

    def display_layout(self) -> None:

        theme_toggle = {
            "System": Qt.ColorScheme.Unknown,
            "Light": Qt.ColorScheme.Light,
            "Dark": Qt.ColorScheme.Dark,
        }
        theme_layout = QHBoxLayout()
        theme_label = QLabel("Theme: ")
        self.theme_combobox = QComboBox()
        self.theme_combobox.addItems(
            [
                "System",
                "Light",
                "Dark",
            ]
        )
        self.theme_combobox.setCurrentText(self.config["DISPLAY"]["theme"])

        theme_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        theme_layout.addWidget(theme_label)
        theme_layout.addWidget(self.theme_combobox)
        theme_layout.addStretch()

        self.theme_combobox.currentTextChanged.connect(
            lambda text: QGuiApplication.styleHints().setColorScheme(theme_toggle[text])  # noqa
        )

        self.display_container.setLayout(theme_layout)

    def reset_connection(self) -> None:
        """Clear the startup connection and restore the unconnected layout."""
        self.config["STARTUP_CONNECTION"]["startup_db"] = "None"
        with open(self.config_path, "w") as configfile:
            self.config.write(configfile)
        self.configuration_layout.setCurrentIndex(0)

    def set_connection(self) -> None:
        """Save the selected startup database path in the configuration file."""
        # Obtain the filename
        db_filename = QFileDialog.getOpenFileName(
            parent=self,
            caption="OpenFile",
            directory=DEFAULT_DIALOG_PATH,
            filter="Sqlite Database (*.db)",
            options=QT_FILEPATH_OPTION,
        )[0]

        # If the filename is not blank or the user does not cancel, update the configuration file and layout.
        if db_filename != "":
            self.db_label.setText(db_filename)
            self.configuration_layout.setCurrentIndex(1)
            self.startup_db = db_filename
            self.config["STARTUP_CONNECTION"]["startup_db"] = db_filename
            with open(self.config_path, "w") as configfile:
                self.config.write(configfile)
            self.configuration_layout.setCurrentIndex(1)

    def delete_configuration(self) -> None:
        """Delete the user's configuration file."""
        os.remove(self.config_path)
        self.close()
        # noinspection PyUnresolvedReferences
        self.parent().main_window.close()
        QCoreApplication.instance().quit()

    def accept(self) -> None:
        """Close the settings window after pressing "OK"."""
        logging.info("Settings accepted.")
        self.config["DISPLAY"]["theme"] = self.theme_combobox.currentText()
        with open(self.config_path, "w") as configfile:
            self.config.write(configfile)
        self.close()

    def closeEvent(self, event: QCloseEvent) -> None:
        """
        Close the settings window.

        Parameters
        ----------
        event : QCloseEvent
            a QCloseEvent
        """
        logging.info("Settings window closed.")

        event.accept()  # let the window close
