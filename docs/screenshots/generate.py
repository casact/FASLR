"""Build the documentation illustrations from an isolated checkout of the GUI."""

import os
import shutil
import subprocess
import sys
from importlib.metadata import distribution
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

DOCS = Path(__file__).resolve().parents[1]
ROOT = DOCS.parent
OUTPUT = DOCS / "_generated"


def prepare(work: Path) -> dict[str, str]:
    """
    Keep user databases, startup connections, fonts and caches out of captures.

    Parameters
    ----------
    work : Path
        Temporary workspace to create for one theme.

    Returns
    -------
    dict[str, str]
        Environment variables for running Qt offscreen with the isolated application
        files and font settings.
    """
    # An editable install reads faslr.ini from the source tree on import.
    # Copy only application sources and assets, before importing any FASLR module.
    package = ROOT / "faslr"
    for pattern in ("*.py", "*.svg", "samples/*.csv", "templates/config_template.ini"):
        for source in package.rglob(pattern):
            target = work / source.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    fonts = distribution("matplotlib").locate_file("matplotlib/mpl-data/fonts/ttf")
    config = work / "fonts.conf"
    config.write_text(
        f"<fontconfig><dir>{escape(str(fonts))}</dir>"
        f"<cachedir>{escape(str(work / 'fonts'))}</cachedir></fontconfig>"
    )
    return {
        "PATH": os.environ["PATH"],
        "HOME": str(work),
        "PYTHONPATH": os.pathsep.join((str(work), str(ROOT))),
        "PYTHONHASHSEED": "0",
        "PYTHONNOUSERSITE": "1",
        "QT_QPA_PLATFORM": "offscreen",
        "QT_STYLE_OVERRIDE": "Fusion",
        "QT_FONT_DPI": "96",
        "QT_SCALE_FACTOR": "2",
        "FONTCONFIG_FILE": str(config),
        "MPLBACKEND": "Agg",
        "MPLCONFIGDIR": str(work / "matplotlib"),
        "TZ": "UTC",
        "LC_ALL": "C.UTF-8",
    }


def generate(selected: str = "") -> None:
    """
    Generate light and dark screenshots for the FASLR documentation.

    Render each scene in both themes and verify that the two PNGs exist
    and differ before saving them in ``docs/_generated/screenshots/``.

    Parameters
    ----------
    selected : str, optional
        A scene name such as ``analysis/heatmap`` to update only that screenshot pair.
        An empty string renders all scenes and removes obsolete screenshots.

    Raises
    ------
    RuntimeError
        If rendering fails, a theme is missing, or a pair of images is identical.
    subprocess.TimeoutExpired
        If rendering one theme takes longer than 180 seconds.
    """
    with TemporaryDirectory(prefix="faslr-docs-") as directory:
        work = Path(directory)
        for scheme in ("Light", "Dark"):
            scene = work / scheme
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "docs.screenshots.render",
                    scheme,
                    selected,
                ],
                cwd=scene,
                env=prepare(scene),
                capture_output=True,
                text=True,
                timeout=180,
            )
            if result.returncode:
                raise RuntimeError(
                    f"{scheme} screenshot generation failed\n{result.stdout}\n{result.stderr}"
                )
        generated = work / "Light/generated"
        dark = work / "Dark/generated"
        names = {path.relative_to(generated) for path in generated.rglob("*.png")}
        if not names or names != {
            path.relative_to(dark) for path in dark.rglob("*.png")
        }:
            raise RuntimeError("Expected a light and dark image for every scene.")
        for name in names:
            source = dark / name
            light = generated / name
            if source.read_bytes() == light.read_bytes():
                raise RuntimeError(
                    f"Identical light and dark captures for {light.name}"
                )
            source.rename(light.with_stem(light.stem + "-dark"))
        OUTPUT.mkdir(exist_ok=True)
        for path in generated.rglob("*"):
            if path.is_file():
                target = OUTPUT / path.relative_to(generated)
                target.parent.mkdir(parents=True, exist_ok=True)
                if not target.exists() or target.read_bytes() != path.read_bytes():
                    shutil.copyfile(path, target)
        if selected:
            return
        for path in (OUTPUT / "screenshots").rglob("*.png"):
            if not (generated / path.relative_to(OUTPUT)).exists():
                path.unlink()


if __name__ == "__main__":
    generate(os.environ.get("SCENE", ""))
