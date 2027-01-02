# Contributing Guide

The purpose of this guide is to help people get started with making contributions to FASLR. As the project grows these, guidelines should help to establish conventions to keep things organized between contributors.

Since FASLR is still a young project, I would expect these guidelines to rapidly change - for example, there is currently no naming convention for the unit tests, so one will be established in the near future. 

## Development environment

Use Python 3.14 and [uv](https://docs.astral.sh/uv/). Run this command from
the repository root to install the application, Ruff, tests and documentation
dependencies from `uv.lock`.

```shell
uv sync --locked --extra all
```

See [Continuous Integration](docs/contributing/workflows.rst) for
instructions on running the checks locally, reading test coverage and
previewing documentation changes.

For GUI changes, update the [screenshot scenes](docs/contributing/screenshots.rst)
and related instructions. Run `make -C docs html SPHINXOPTS=-W` and review the
rendered pages. Leave generated PNGs out of commits.

## Linting and formatting

Run both checks before opening a pull request. GitHub Actions runs the same
checks on pushes and pull requests.

```shell
uv run --locked ruff check .
uv run --locked ruff format --check .
```

To apply automatic lint fixes, sort imports and format your changes, pass
the paths you edited to both commands. For example, for a change to the
project explorer, run the following commands and review the diff.

```shell
uv run --locked ruff check --fix faslr/project/explorer.py
uv run --locked ruff format faslr/project/explorer.py
git diff -- faslr/project/explorer.py
```

In lists with two or more elements, put each element on its own line.
When importing multiple names from one module, use parentheses and put
each name on its own line. In both cases, include a trailing comma so
Ruff preserves the line breaks. See [AGENTS.md](AGENTS.md) for examples.

### IDE

I would recommend using PyCharm since it enforces PEP8 and comes with many other features that aid development, like setting up the virtual environment and marking the namespace package. However, you shouldn't feel bound to use this if you have confidence in another IDE.

### Namespace Package

If your IDE has the ability to mark the directory [FASLR/faslr](https://github.com/casact/FASLR/tree/main/faslr) as the Namespace Package, please do so.

## Python docstrings

Use NumPy-style docstrings for Python code. For multiline docstrings, put
the opening `"""` on its own line and start the summary on the next line
(Ruff D213). Keep one-line docstrings inline.
List parameters in signature order, omitting `self` and `cls`. Describe
both the type and purpose of each parameter and result.

```python
def subset_dict(input_dict: dict, keys: list) -> dict:
    """
    Select dictionary entries by key.

    Parameters
    ----------
    input_dict : dict
        Dictionary to select entries from.
    keys : list
        Keys to retain, in the desired order.

    Returns
    -------
    dict
        Entries corresponding to the requested keys.

    Raises
    ------
    KeyError
        If a requested key is missing from the dictionary.
    """
    return {key: input_dict[key] for key in keys}
```

Omit `Returns` when a function only returns `None`. Use `Yields` for
generators and pytest fixtures that yield a value. Include units, defaults
and constraints where they affect the caller.

## Commit Guide

Commit messages should be prefixed with a semantic tag followed by a brief summary of the commit's purpose. If necessary, you may add paragraphs to describe what you are doing. Below is a list of prefixes loosely based off of [this guide](https://gist.github.com/joshbuchea/6f47e86d2510bce28f8e7f42ae84c716):

- `FEAT`: A new feature for the user.
- `FIX`: Bug fixes.
- `DOCS`: Changes to the documentation.
- `STYLE`: Formatting, missing semi colons, etc; no production code change.
- `REFACTOR`: Refactoring production code, e.g. renaming a variable.
- `TEST`: Making changes to the test suite, no production code change.
- `CHORE`: Updating grunt tasks etc.; no production code change.
- `DEPR`: Deprecation of existing features.

The semantic tag should be capitalized, followed by a colon. The portion that follows after that should begin with a capital letter and end with a period. For example:

```
FEAT: Add a label to describe triangle metadata. 
^--^  ^----------------------------------------^
|     |
|     +-> Summary.
|
+-------> Type: chore, docs, feat, fix, refactor, style, or test.
```

## Unit Testing

The unit tests for the project can be found in [FASLR/faslr/tests](https://github.com/casact/FASLR/tree/main/faslr/tests). These are tested using [pytest](https://docs.pytest.org/en/7.3.x/).

A special package called [pytest-qt](https://pytest-qt.readthedocs.io/en/latest/intro.html), which is part of the pytest framework, is used to test the GUI components of FASLR. This is used to simulate user actions, such as clicks and button presses.

## Pull Requests

When making a pull request, please associate it with an outstanding issue. Make sure to run the unit tests using pytest and that they pass. If you are adding a new feature that currently does not have an existing test, please create one for it.
