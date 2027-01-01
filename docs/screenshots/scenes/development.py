"""Development factor screenshots."""

from docs.screenshots.fixtures import development_fixture
from docs.screenshots.scenes import screenshot
from docs.screenshots.window import capture
from faslr.__main__ import MainWindow
from faslr.factor import AddLDFDialog


@screenshot("analysis/chain-ladder")
def chain_ladder(window: MainWindow):
    """
    Display the chain ladder development table.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the chain ladder factor table.
    """
    development_fixture(window)
    return capture(window)


@screenshot("analysis/heatmap")
def heatmap(window: MainWindow):
    """
    Highlight unusually high or low link ratios.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with link ratios shaded by magnitude.
    """
    development = development_fixture(window)
    development.check_heatmap.setChecked(True)
    return capture(window)


@screenshot("analysis/custom-ldfs")
def custom_ldfs(window: MainWindow):
    """
    Show a five-year straight average alongside the available averages.

    Parameters
    ----------
    window : MainWindow
        Main window supplied by the scene renderer.

    Returns
    -------
    QPixmap
        Framed workspace with the available averages and custom average dialogs side by
        side.
    """
    development = development_fixture(window)
    development.add_ldf_btn.click()
    averages = development.ldf_average_box
    averages.resize(540, 230)
    # Show the Add Average form without blocking the renderer in QDialog.exec().
    form = AddLDFDialog(parent=averages)
    form.type_combo.setCurrentText("Straight")
    form.year_spin.setValue(5)
    form.avg_label.setText("5-year straight average")
    return capture(window, form, size=(360, 170), alongside=averages)
