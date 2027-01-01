# FASLR agent guidelines

## Type annotations

Fully annotate every new or modified Python function and method, including
constructors, nested helpers, tests and fixtures. Annotate every parameter
except an implicit `self` or `cls`. Specify the return type, including
`-> None` when there is no result. For generators and yielding fixtures,
describe the yielded values with `Iterator[T]` or `Generator`.

Use concrete types that match the implementation and docstring. Include
`None` in the type when it is accepted. Avoid using `Any` merely to satisfy
a checker. Put each parameter of a multi-parameter signature on its own
line with a trailing comma.

## Code comments

Keep implementation comments brief. Explain why a non-obvious decision
matters, such as which failure it prevents or which assumption it relies
on. Place the comment immediately above the relevant code. Skip obvious
steps and avoid repeating the docstring. Add more detail when requested.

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
