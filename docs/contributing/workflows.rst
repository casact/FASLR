Continuous Integration
======================

FASLR uses continuous integration (CI) to check code style and run the
test suite on pushes and pull requests. A separate workflow publishes
the documentation after a successful build on ``main``.

GitHub Actions runs all three workflows. When you push to a branch with
an open pull request, you may see two runs for the same commit.
Open the **Checks** tab on the pull request or the
`Actions page <https://github.com/casact/FASLR/actions>`_ to see the logs.
If a job fails, expand the first failed step to find the error.

Run the examples below from the repository root with Python 3.14 and
``uv``. Install the development, test and documentation dependencies first.

.. code-block:: shell

   uv sync --locked --extra all

Ruff
----

The `Ruff workflow <https://github.com/casact/FASLR/blob/main/.github/workflows/ruff.yml>`_
checks lint rules and import order, then checks formatting. It reports
problems without editing files. Run both commands locally even if the
first one fails.

.. code-block:: shell

   uv run --locked ruff check .
   uv run --locked ruff format --check .

If **Check lint and imports** fails, look for a rule code such as
``I001`` (unsorted imports) or ``F401`` (unused import). If **Check
formatting** fails, preview the proposed changes for a reported file.

.. code-block:: shell

   uv run --locked ruff format --diff faslr/project.py

Use ``ruff check --fix`` for automatic lint fixes and ``ruff format`` to
apply formatting. Review the diff and rerun both checks.

Unit Tests
----------

The `Unit Tests workflow <https://github.com/casact/FASLR/blob/main/.github/workflows/tests.yml>`_
runs the **Test Coverage** job. It starts a virtual display with Xvfb
for the Qt tests, prepares the sample database and configuration, then
runs pytest. The job prints coverage in the log and uploads the XML
report to Codecov.

.. warning::

   The database generator replaces ``sample.db`` in the repository root.
   Back up any changes you want to keep before running it.

In a fresh checkout, prepare the test data once. The configuration script
creates ``faslr/faslr.ini`` only if it is missing.

.. code-block:: shell

   uv run --locked python faslr/samples/db/generate_sample_db.py
   uv run --locked python faslr/tests/copy_config.py

From a desktop session, run the suite with coverage and look for the
``TOTAL`` row at the end of the coverage table.

.. code-block:: shell

   uv run --locked --extra test pytest faslr/tests \
       --cov-config=faslr/tests/.coveragerc --cov=./ --cov-report=term

On a Linux machine without a display, use Xvfb to run the suite.

.. code-block:: shell

   xvfb-run -a uv run --locked --extra test pytest faslr/tests

Docs
----

The `Docs workflow <https://github.com/casact/FASLR/blob/main/.github/workflows/docs.yml>`_
builds the HTML and sample database on GitHub Actions using the locked
dependencies. It checks that the Continuous Integration and Roadmap pages
exist. Pull requests and branch pushes run these checks without publishing.

Only a successful push to ``main`` sends the built files to the server over
SSH. The server runs ``docs/build_docs.sh`` to generate the schema diagrams,
update the media checkout and publish the site. If the build fails, check
the Sphinx or sample database step before investigating the server.

To preview your checkout without publishing, build the HTML locally.
The ``-W`` option treats Sphinx warnings as errors.

.. code-block:: shell

   uv run --locked --extra docs sphinx-build -W -b html docs docs/_build/html

Open ``docs/_build/html/index.html`` in your browser and follow the links
to the pages you changed.
