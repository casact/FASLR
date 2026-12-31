# FASLR agent guidelines

## Code style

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

## Python docstrings

Write complete docstrings for new Python modules, classes, functions, and
methods, including constructors, nested helpers, tests, and fixtures. Keep
docstrings accurate when changing behavior or signatures. Leave unrelated
legacy docstring cleanup for a separate change.

Use the project's Sphinx field lists. Start with a concise description of
what the callable does. Document each parameter except ``self`` and ``cls``
with ``:param name:``. Explain defaults, units, and constraints when they
affect how the caller uses the function. Include parameter types in the
signature or in ``:type name:`` fields.

Describe the result with ``:return:`` and specify its type with ``:rtype:``.
For functions that return no value, ``:rtype: None`` is sufficient.
For generators, use ``:yields:`` and ``:ytype:`` to describe each yielded
value. Document relevant exceptions with ``:raises ExceptionType:``.
Type hints alone do not explain the purpose of a parameter or result.
