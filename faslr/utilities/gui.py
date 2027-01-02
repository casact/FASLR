from PyQt6.QtWidgets import (
    QTabWidget,
    QWidget,
)


def open_item_tab(title: str, tab_widget: QTabWidget, item_widget: QWidget) -> None:
    """
    Add a tab and immediately give it focus.

    Parameters
    ----------
    title : str
        The name of the tab to be opened.
    tab_widget : QTabWidget
        The QTabWidget object to which the tab will be added.
    item_widget : QWidget
        The widget object representing the tab to be opened.
    """
    tab_widget.addTab(item_widget, title)

    new_index = tab_widget.count()
    tab_widget.setCurrentIndex(new_index - 1)
