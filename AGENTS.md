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

After editing Python files, run `uv run --locked ruff check .` and
`uv run --locked ruff format --check .` from the repository root.
