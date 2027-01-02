"""Launches the main application. This module is the entry point for running FASLR."""

import logging
import os
import platform
import sys
from pathlib import Path
from shutil import copyfile

from PyQt6.QtCore import (
    QEvent,
    Qt,
    QThreadPool,
)
from PyQt6.QtGui import (
    QGuiApplication,
    QIcon,
)
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QMainWindow,
    QMenu,
    QMessageBox,
    QSplitter,
    QStatusBar,
    QSystemTrayIcon,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from sqlalchemy.exc import SQLAlchemyError

import faslr.core as core
from faslr.analysis import AnalysisTab
from faslr.connection import populate_project_tree
from faslr.constants import (
    APPLICATION_NAME,
    CONFIG_PATH,
    CONFIG_TEMPLATES_PATH,
    DESKTOP_FILE_NAME,
    DISPLAY_NAME,
    ICONS_PATH,
    LOG_PATH,
)
from faslr.desktop import sync_launcher_icon
from faslr.menu import MainMenuBar
from faslr.project import (
    ProjectModel,
    ProjectTreeView,
)
from faslr.style.main import (
    MAIN_WINDOW_BACKGROUND_COLOR_DARK,
    MAIN_WINDOW_BACKGROUND_COLOR_LIGHT,
    MAIN_WINDOW_HEIGHT,
    MAIN_WINDOW_TITLE,
    MAIN_WINDOW_WIDTH,
)
from faslr.utilities.sample import load_sample


class MainWindow(QMainWindow):
    def __init__(
        self,
        application: QApplication | None = None,
    ) -> None:
        """
        Initialize the main window, project tree and analysis tabs.

        Parameters
        ----------
        application : QApplication, optional
            The QApplication instance used to launch FASLR.
        """
        super().__init__()
        logging.info("Main window initialized.")

        self.application: QApplication | None = application
        self.db: str | None = None
        self.connection_established = False

        # Set the starting dimensions of the main window.
        self.resize(MAIN_WINDOW_WIDTH, MAIN_WINDOW_HEIGHT)

        self.analysis_pane = QTabWidget()
        self.tray_icon = None
        self.apply_color_scheme(scheme=QGuiApplication.styleHints().colorScheme())

        self.setWindowTitle(MAIN_WINDOW_TITLE)

        self.layout = QVBoxLayout()

        self.body_layout = QHBoxLayout()

        self.menu_bar = MainMenuBar(parent=self)

        self.setStatusBar(QStatusBar(self))

        self.menu_bar.toggle_project_actions()

        # Navigation pane for project hierarchy

        self.project_pane = ProjectTreeView(parent=self)
        self.project_pane.setHeaderHidden(False)

        self.project_model = ProjectModel()

        self.project_pane.setModel(self.project_model)

        splitter = QSplitter(orientation=Qt.Orientation.Horizontal)
        splitter.addWidget(self.project_pane)

        # Triangle placeholder

        self.auto_triangle = load_sample("us_industry_auto")
        self.xyz_triangle = load_sample("uspp_incr_case")

        QGuiApplication.styleHints().colorSchemeChanged.connect(self.apply_color_scheme)
        self.auto_tab = AnalysisTab(triangle=self.auto_triangle)
        self.xyz_tab = AnalysisTab(triangle=self.xyz_triangle)

        self.analysis_pane.setTabsClosable(True)
        self.analysis_pane.setMovable(True)
        self.analysis_pane.addTab(self.auto_tab, "Auto")
        self.analysis_pane.addTab(self.xyz_tab, "XYZ")

        # noinspection PyUnresolvedReferences
        self.analysis_pane.tabCloseRequested.connect(self.remove_tab)

        splitter.addWidget(self.analysis_pane)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes(
            [
                280,
                150,
            ]
        )

        self.body_layout.addWidget(splitter)
        self.body_container = QWidget()
        self.body_container.setLayout(self.body_layout)
        self.main_container = QWidget()
        self.layout.addWidget(self.menu_bar)
        self.layout.addWidget(self.body_container, stretch=1)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.main_container.setLayout(self.layout)

        # Otherwise, we get too much space between the menu bar and the top of the app and between
        # the menu bar and body pane
        self.layout.setSpacing(0)
        self.layout.setContentsMargins(0, 0, 0, 0)

        self.setCentralWidget(self.main_container)

        # If a startup db is indicated, connect to it and populate the project tree with its contents.
        if core.db:
            try:
                populate_project_tree(db_filename=core.db, main_window=self)
            except (ValueError, OSError, SQLAlchemyError) as error:
                QMessageBox.warning(self, "Cannot open startup database", str(error))

        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray_icon = QSystemTrayIcon(self.windowIcon(), self)
            self.tray_icon.setToolTip(MAIN_WINDOW_TITLE)
            menu = QMenu(self)
            menu.addAction(f"Show {DISPLAY_NAME}", self.show_from_tray)
            menu.addAction("Quit", self.close)
            self.tray_icon.setContextMenu(menu)
            self.tray_icon.activated.connect(self.tray_activated)
            self.tray_icon.show()

    def tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            self.show_from_tray()

    def show_from_tray(self) -> None:
        self.setWindowState(self.windowState() & ~Qt.WindowState.WindowMinimized)
        self.show()
        self.raise_()
        self.activateWindow()

    def apply_color_scheme(
        self,
        scheme: Qt.ColorScheme,
    ) -> None:
        """
        Update the window palette, application icons and tab close buttons.

        Parameters
        ----------
        scheme : Qt.ColorScheme
            Desktop color scheme. An unknown scheme uses the light theme.
        """
        QApplication.setPalette(QApplication.style().standardPalette())

        palette = self.palette()
        if scheme == Qt.ColorScheme.Dark:
            color = MAIN_WINDOW_BACKGROUND_COLOR_DARK
            icon_name = "faslr-dark.svg"
            close_icon = "tab-close-dark.svg"
            hover_color = "#606369"
        else:
            color = MAIN_WINDOW_BACKGROUND_COLOR_LIGHT
            icon_name = "faslr.svg"
            close_icon = "tab-close-light.svg"
            hover_color = "#e3e5e9"

        self.analysis_pane.tabBar().setStyleSheet(f"""
            QTabBar::close-button {{
                image: url("{Path(ICONS_PATH, close_icon).as_posix()}");
                width: 20px;
                height: 20px;
            }}
            QTabBar::close-button:hover {{
                background-color: {hover_color};
                border-radius: 5px;
            }}
        """)

        icon = QIcon(ICONS_PATH + icon_name)
        QApplication.setWindowIcon(icon)
        if self.tray_icon is not None:
            self.tray_icon.setIcon(icon)
        if self.application is not None:
            sync_launcher_icon(icon_name)

        palette.setColor(self.backgroundRole(), color)
        self.setPalette(palette)

    def remove_tab(self, index: int) -> None:
        """
        Remove an open tab from the analysis pane.

        Parameters
        ----------
        index : int
            Zero-based position of the tab to close.
        """
        widget = self.analysis_pane.widget(index)
        self.analysis_pane.removeTab(index)
        if widget is not None and getattr(widget, "project_id", None) is not None:
            widget.deleteLater()

    def closeEvent(self, event: QEvent) -> None:
        """
        Close the main window.

        Parameters
        ----------
        event : QEvent
            Close event sent to the window.
        """
        logging.info("Main window closed.")

        if self.tray_icon is not None:
            self.tray_icon.hide()

        event.accept()  # let the window close


if __name__ == "__main__":
    # Get OS information from the user.
    os_name = platform.platform()

    # Get max thread count.
    max_threads = QThreadPool().maxThreadCount()

    # Initialize logging.
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    logging.basicConfig(
        filename=LOG_PATH,
        filemode="w",
        format="%(asctime)s,%(msecs)d %(name)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
        level=logging.DEBUG,
    )

    logging.info("Begin logging.")
    logging.info("FASLR initialized on " + os_name)
    logging.info("%d threads available for computation." % max_threads)

    # Initialize configuration file if it does not exist.
    if not os.path.exists(CONFIG_PATH):
        logging.info(
            msg="No configuration file detected. Initializing a new one from template."
        )

        os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
        copyfile(src=CONFIG_TEMPLATES_PATH, dst=CONFIG_PATH)

    # Set the Wayland app ID before Qt initializes the desktop connection.
    QApplication.setApplicationName(APPLICATION_NAME)
    QApplication.setDesktopFileName(DESKTOP_FILE_NAME)
    app = QApplication(sys.argv)

    window = MainWindow(application=app)

    window.show()

    app.exec()
