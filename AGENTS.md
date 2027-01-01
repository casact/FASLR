# FASLR agent guidelines

## Code style

When writing or editing a function or method signature with two or more
parameters, put each parameter on its own line, even if the signature
would fit on one line. Count `self` and `cls` as parameters. Include a
trailing comma after the last parameter so Ruff preserves the layout.
Align the closing parenthesis with `def`. Signatures with zero or one
parameter can stay inline.

```python
def test_config_copy(
    setup_config: Path,
    tmp_path: Path,
) -> None:
    assert setup_config.parent == tmp_path
```

When writing or editing a list with two or more elements, put each element
on its own line, even if the list would fit on one line. Empty and
single-element lists can stay inline. Include a trailing comma after the last
element of a multiline list so Ruff preserves the layout.

```python
VALUE_TYPES = [
    "Values",
    "Link Ratios",
    "Diagnostics",
]
```

When importing two or more names from the same module, use parentheses
and put each name on its own line. Include a trailing comma after the
last name so Ruff preserves the layout. Keep single-name imports inline.

```python
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
)
```

After editing Python files, run `uv run --locked ruff check .` and
`uv run --locked ruff format --check .` from the repository root.
