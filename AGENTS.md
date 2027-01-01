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

## Python docstrings

Write complete docstrings for new Python modules, classes, functions, and
methods, including constructors, nested helpers, tests, and fixtures. Keep
docstrings accurate when changing behavior or signatures. Leave unrelated
legacy docstring cleanup for a separate change.

Use NumPy-style docstrings. See the [contributor example](CONTRIBUTING.md#python-docstrings).
For multiline docstrings, put the opening `"""` on its own line and start
the summary on the next line (Ruff D213). Keep one-line docstrings inline.
Use a concise summary with an imperative verb for functions and
methods. Separate the summary, any extended description and each section
with a blank line. Underline each section heading with hyphens.

- In `Parameters`, list arguments in signature order, omitting `self` and
  `cls`. Give each argument a `name : type` line and an indented description.
  Mark optional arguments and explain meaningful defaults, units and limits.
- In `Returns`, give the result type and an indented explanation. Omit this
  section when the callable only returns `None`. For generators and yielding
  fixtures, describe each yielded value and type under `Yields`.
- Use `Raises` for relevant exceptions and explain what triggers each one.
  Document public attributes under `Attributes` when applicable.

Keep Python type annotations and docstrings consistent. Preserve Sphinx
directive syntax in the reStructuredText documentation.
