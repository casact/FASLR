"""Create a portable, side-by-side report without storing baseline PNGs in Git."""

from argparse import ArgumentParser
from html import escape
from pathlib import Path
from shutil import copyfile
from urllib.parse import quote


def images(root: Path) -> dict[Path, Path]:
    """
    Index captures by feature and name.

    Parameters
    ----------
    root : Path
        Directory to search recursively for PNG files.

    Returns
    -------
    dict[Path, Path]
        Paths relative to the screenshot directory mapped to their source files.
    """
    return {path.relative_to(root): path for path in root.rglob("*.png")}


def report(before: Path, after: Path, output: Path) -> None:
    """
    Show additions, removals and changed images at their original resolution.

    Parameters
    ----------
    before : Path
        Directory of baseline screenshots.
    after : Path
        Directory of newly rendered screenshots.
    output : Path
        Directory for the HTML report and copies of the affected images.

    Raises
    ------
    ValueError
        If the new screenshot directory contains no PNGs.
    """
    base = images(before)
    current = images(after)
    if not current:
        raise ValueError("The current checkout did not generate any screenshots.")
    output.mkdir(parents=True, exist_ok=True)
    sections = []
    for name in sorted(base.keys() | current.keys()):
        if name not in base:
            status = "Added"
        elif name not in current:
            status = "Removed"
        elif base[name].read_bytes() == current[name].read_bytes():
            continue
        else:
            status = "Changed"
        sections.append(f"<h2>{status} · {escape(str(name))}</h2><section>")
        for label, files in (("Before", base), ("After", current)):
            if name not in files:
                sections.append("<div>Absent</div>")
                continue
            path = Path(label) / name
            (output / path).parent.mkdir(parents=True, exist_ok=True)
            copyfile(files[name], output / path)
            url = quote(path.as_posix())
            sections.append(
                f'<div>{label}<a href="{url}"><img src="{url}" alt="{label}"></a></div>'
            )
        sections.append("</section>")
    body = "".join(sections) or "<p>All screenshots are identical.</p>"
    (output / "index.html").write_text(
        """<!doctype html><meta charset="utf-8"><title>FASLR screenshot changes</title>
        <style>body{font:16px system-ui;margin:3%;color:#182130}
        section{display:grid;grid-template-columns:1fr 1fr;gap:20px}
        div{min-width:0}img{display:block;max-width:100%;margin:10px 0 24px}
        h2{font-size:18px;border-top:1px solid #ccc;padding-top:20px}</style>
        <h1>FASLR screenshot changes</h1>"""
        + body
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    report(args.before, args.after, args.output)
