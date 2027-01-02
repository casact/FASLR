"""
Render FASLR documentation screenshots for one Qt color scheme.

``generate.py`` starts this script in a separate temporary workspace for
each theme. Both runs use the same relative filenames. After validating
the image pairs, ``generate.py`` adds the ``-dark`` suffix to the dark PNGs
and copies the results into ``docs/_generated/``.
"""

import logging
import random
import sys
from pathlib import Path
from unittest.mock import patch

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from PyQt6.QtCore import (
    QEvent,
    QLocale,
    Qt,
)
from PyQt6.QtGui import (
    QFont,
    QStyleHints,
)
from PyQt6.QtWidgets import QApplication

import faslr.database.core as core
from docs.screenshots.scenes import (
    Scene,
    discover,
)
from docs.screenshots.window import DarkFusion
from faslr.__main__ import MainWindow
from faslr.constants import CONFIG_TEMPLATES_PATH

OUTPUT = Path("generated")


def render(
    name: str,
    scene: Scene,
) -> None:
    """
    Run one scene and save its image to ``generated/screenshots/<name>.png``.

    Reset the random seeds and database connection state, then pass a fresh
    FASLR window to the scene. After saving the image, close the figures
    and windows and dispose of the project database engine if one was used.

    Parameters
    ----------
    name : str
        Registered scene name, such as ``analysis/heatmap``.
    scene : Scene
        Function that takes a ``MainWindow`` and returns a Qt ``QPixmap`` or a
        standalone Matplotlib ``Figure``.

    Raises
    ------
    RuntimeError
        If the pixmap is null or Qt cannot save it.
    """
    # Seeds ensure that we get reproducible screenshots.
    random.seed(42)
    np.random.seed(42)
    core.set_db(None)
    core.connection_established = False
    window = MainWindow()
    window.resize(1400, 740)
    window.show()
    QApplication.processEvents()
    target = OUTPUT / "screenshots" / f"{name}.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    with plt.rc_context():
        image = scene(window)
        if isinstance(image, Figure):
            image.savefig(target, dpi=image.dpi * window.devicePixelRatioF())
        elif image.isNull() or not image.save(str(target)):
            raise RuntimeError(f"Could not capture {name}")
    plt.close("all")
    # Dispose of the database engine.
    if window.project_model.manager:
        window.project_model.manager.engine.dispose()
    # Close all application windows.
    for widget in QApplication.topLevelWidgets():
        widget.close()
    # Delete the underlying main window once it is safe to do so.
    window.deleteLater()
    # Process the pending deletion events.
    QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def main() -> None:
    """
    Configure Qt and render the scenes requested by ``generate.py``.

    ``generate.py`` passes two command-line arguments to this process.
    ``sys.argv[1]`` selects the Qt color scheme (``Light`` or ``Dark``).
    ``sys.argv[2]`` is a registered scene name or an empty string (``""``).
    A name selects one screenshot. An empty string renders every scene.

    Use a fixed locale, font and widget style for reproducible captures.
    Override Qt's color scheme detection because the offscreen platform
    reports the scheme as unknown.

    Raises
    ------
    RuntimeError
        If the workspace isolation check fails.
    ValueError
        If the requested scene name is not registered.
    """
    # Safety check to prevent accidentally running against the actual FASLR development environment.
    if (
        Path(CONFIG_TEMPLATES_PATH).resolve().parents[2] != Path.cwd()
        or Path.cwd() == Path(__file__).resolve().parents[2]
    ):
        raise RuntimeError("Run generate.py to create an isolated workspace.")
    QLocale.setDefault(QLocale("en_US"))
    app = QApplication([])
    app.setStyle("Fusion")
    app.setFont(QFont("DejaVu Sans", 10))
    # Disable the blinking text cursor in Qt input fields.
    app.setCursorFlashTime(0)
    # Persist the same QApplication between screenshots.
    app.setQuitOnLastWindowClosed(False)
    scheme = Qt.ColorScheme[sys.argv[1]]
    if scheme == Qt.ColorScheme.Dark:
        app.setStyle(DarkFusion("Fusion"))
    # The offscreen platform ignores setColorScheme and always reports Unknown.
    with patch.object(QStyleHints, "colorScheme", new=lambda self: scheme):
        logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
        scenes = discover()
        selected = sys.argv[2]
        if selected:
            if selected not in scenes:
                raise ValueError(
                    f"Unknown scene {selected!r}. Choose from: {', '.join(sorted(scenes))}"
                )
            render(selected, scenes[selected])
        else:
            for name, scene in scenes.items():
                render(name, scene)


if __name__ == "__main__":
    main()
