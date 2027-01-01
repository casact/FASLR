"""
Map screenshot names to the Python functions that create them.

``render.py`` calls ``discover()`` to import the scene modules. As each
module loads, its ``@screenshot`` decorators populate ``SCENES``. The
renderer then calls the selected functions with a fresh window for each
scene and saves the returned images.
"""

import re
from collections.abc import Callable
from importlib import import_module
from pkgutil import iter_modules
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from matplotlib.figure import Figure
    from PyQt6.QtGui import QPixmap

    from faslr.__main__ import MainWindow

type Scene = Callable[[MainWindow], QPixmap | Figure]

SCENES: dict[str, Scene] = {}


def screenshot(name: str) -> Callable[[Scene], Scene]:
    """
    Create a decorator that registers a screenshot under a unique name.

    For example, ``@screenshot("analysis/heatmap")`` registers the function
    used by ``SCENE=analysis/heatmap``. The same name determines the PNG path
    and serves as the argument to the Sphinx ``screenshot`` directive.

    Parameters
    ----------
    name : str
        Scene name in ``feature/name`` form. Each part may contain lowercase letters,
        digits and hyphens. Omit the file extension.

    Returns
    -------
    Callable[[Scene], Scene]
        A decorator that adds the scene function to ``SCENES``.

    Raises
    ------
    ValueError
        If the name is invalid, ends in the reserved ``-dark`` suffix or is already
        registered when the decorator runs.
    """
    if not re.fullmatch(r"[a-z0-9-]+/[a-z0-9-]+", name) or name.endswith("-dark"):
        raise ValueError(f"Invalid screenshot name: {name}")

    def register(function: Scene) -> Scene:
        """
        Store the decorated function without running it.

        Parameters
        ----------
        function : Scene
            A function that accepts a ``MainWindow`` and returns a Qt ``QPixmap`` or a
            Matplotlib ``Figure``.

        Returns
        -------
        Scene
            The original function, unchanged.

        Raises
        ------
        ValueError
            If another scene already uses this name.
        """
        if name in SCENES:
            raise ValueError(f"Duplicate screenshot: {name}")
        SCENES[name] = function
        return function

    return register


def discover() -> dict[str, Scene]:
    """
    Import the modules in this package and return the scene registry.

    Python runs each module's decorators on its first import. Adding a
    module to this directory makes its decorated scenes discoverable
    without editing ``render.py``.

    Each decorator adds a function to ``SCENES`` without calling it.
    For example, the populated dictionary looks like this::

        SCENES = {
            "analysis/heatmap": heatmap,
            "data/import-wizard": import_wizard,
            "project/settings": settings,
            # ...
        }

    Returns
    -------
    dict[str, Scene]
        The shared ``SCENES`` dictionary mapping names to functions.
    """
    for module in iter_modules(__path__):
        import_module(f"{__name__}.{module.name}")
    return SCENES
