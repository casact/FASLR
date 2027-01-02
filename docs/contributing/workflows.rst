Continuous Integration
======================

FASLR uses continuous integration (CI) to check code style and run the
test suite on pull requests and pushes to ``main``. A separate workflow publishes
the documentation after a successful build on ``main``.

Updating a pull request cancels superseded builds for that pull request.
Publishing a preview and removing it are separate from the build jobs.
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

   uv run --locked ruff format --diff faslr/project/explorer.py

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

Pytest discovers tests under ``faslr/tests``. Request the ``setup_config``
fixture for a writable copy of the configuration template or ``sample_db``
for a writable copy of the generated database. Each test gets its own
temporary directory. The fixtures remove their copies during teardown.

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
builds the checked-out application and documentation in a pinned Linux
environment. It runs the :doc:`screenshot generator <screenshots>` twice
and checks that both sets of images match.

For pull requests from branches in the FASLR repository, open the
**docs-preview** link under **Deployments** on the pull request or use
the link in the Docs workflow summary.
For example, pull request 123 would use
``https://faslr.com/previews/pr-123/``. Each successful build updates the
same public URL. Closing or merging the pull request removes its preview.
Opening a new internal pull request also checks for missed removals.
Maintainers can run **Remove documentation preview** from the Actions
page to retry cleanup for all closed pull requests.

Fork and Dependabot builds skip publication. You can still download the
HTML artifact from the workflow run, extract it and open ``index.html``.
The ``screenshot-comparison`` artifact highlights visual changes.
Both downloads expire after seven days.

The workflow also checks the Continuous Integration and Roadmap links and
generates the sample database. Only a successful push build on ``main``
publishes the production documentation and database over SSH. The server runs
``docs/build_docs.sh`` to generate the schema diagrams and publish the site.

To preview the site locally, run the following command from the repository
root. Setting ``SPHINXOPTS=-W`` tells Sphinx to treat documentation warnings
as errors.

.. code-block:: shell

   make -C docs html SPHINXOPTS=-W

Open ``docs/_build/html/index.html`` in your browser.
