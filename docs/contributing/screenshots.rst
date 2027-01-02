Screenshots and Media
=====================

The documentation build automatically generates screenshots using the
current version of the FASLR source code. To recreate the screenshots for
an earlier version, check out its tag and run the build from the repository
root. This works for revisions that include the generator.

.. code-block:: shell

   make -C docs html SPHINXOPTS=-W

Directory Structure
-------------------

Start in ``docs/screenshots/scenes/`` to change what a screenshot shows.
Each *scene* is a Python function that prepares one screenshot. If several
scenes need the same starting point, put that setup in a helper function
called a *fixture* in ``fixtures.py``.

.. code-block:: text

   docs/
   ├── Makefile                 Build HTML or render screenshots
   ├── conf.py                  Connect Sphinx to the generator
   ├── screenshots/
   │   ├── __init__.py          Define the screenshot package
   │   ├── generate.py          Prepare workspaces and publish PNGs
   │   ├── render.py            Start Qt and run the scenes
   │   ├── fixtures.py          Set up sample data and widgets
   │   ├── window.py            Capture windows and dialogs
   │   ├── compare.py           Compare two sets of screenshots
   │   └── scenes/
   │       ├── __init__.py      Discover and register scenes
   │       ├── development.py   Chain ladder, heatmap and averages
   │       ├── diagnostics.py   Mack tests
   │       ├── exhibit.py       Exhibit builder
   │       ├── importing.py     Import wizard and saved views
   │       ├── projects.py      Connections, folders and segments
   │       ├── settings.py      Startup and plot settings
   │       └── tail.py          Tail plots and rotation chart
   ├── _generated/screenshots/  Generated light and dark PNGs
   └── _build/html/             Finished documentation site

How a screenshot is built
-------------------------

To render just the heatmap, run this command from the repository root.

.. code-block:: shell

   make -C docs screenshots SCENE=analysis/heatmap

The ``screenshots`` target in ``docs/Makefile`` runs ``docs/screenshots/generate.py``
directly to render the selected scene. See :doc:`screenshots/generation`.

.. raw:: html
   :file: ../screenshots/flow.html

.. container:: screenshot-pair

   .. figure:: /_generated/screenshots/analysis/heatmap.png
      :width: 100%
      :alt: Development factors with the heatmap enabled in light mode

      ``heatmap.png``

   .. figure:: /_generated/screenshots/analysis/heatmap-dark.png
      :width: 100%
      :alt: Development factors with the heatmap enabled in dark mode

      ``heatmap-dark.png``

The generator checks both images and saves them in
``docs/_generated/screenshots/analysis/``. Other screenshots and HTML pages
stay unchanged. Omit ``SCENE`` to regenerate all illustrations.

For a full HTML build, Sphinx calls the same generator from ``conf.py``
and copies the images into the site. The :doc:`screenshot directive <screenshots/directive>` automatically
switches between light and dark screenshots to match the documentation theme.

.. code-block:: rst

   .. screenshot:: analysis/heatmap
      :alt: Heatmap of link ratios by accident year and development age

This single directive shows ``heatmap.png`` in light mode and
``heatmap-dark.png`` in dark mode.

Rendering one screenshot
------------------------

Follow the heatmap function in ``docs/screenshots/scenes/development.py``
to see how a scene controls the application.

.. container:: screenshot-steps

   #. **Choose the scene**

      The decorator registers the name used by ``SCENE`` and the
      ``screenshot`` directive. The renderer passes a fresh main window
      to the function.

      .. literalinclude:: ../screenshots/scenes/development.py
         :language: python
         :start-at: @screenshot("analysis/heatmap")
         :end-at: def heatmap(

   #. **Prepare the development table**

      The helper in ``fixtures.py`` loads sample data, opens the development
      tab and sizes the columns. It returns the tab so you can use its controls.

      .. literalinclude:: ../screenshots/scenes/development.py
         :language: python
         :start-at: development = development_fixture(window)
         :end-at: development = development_fixture(window)
         :dedent:

   #. **Turn on the heatmap**

      Checking the box triggers the same color update as clicking
      **Heatmap** in FASLR.

      .. literalinclude:: ../screenshots/scenes/development.py
         :language: python
         :start-at: development.check_heatmap.setChecked(True)
         :end-at: development.check_heatmap.setChecked(True)
         :dedent:

   #. **Capture the window**

      ``capture`` in ``window.py`` draws the title bar and returns the
      full window image. The renderer saves the PNG. The same function
      runs once in light mode and once in dark mode.

      .. literalinclude:: ../screenshots/scenes/development.py
         :language: python
         :start-after: development.check_heatmap.setChecked(True)
         :end-at: return capture(window)
         :dedent:

Adding a screenshot
-------------------

Suppose you want to show the **Preview** tab of the import wizard before
the user saves a triangle.

1. Find a starting point
~~~~~~~~~~~~~~~~~~~~~~~~

Open ``docs/screenshots/scenes/importing.py``. The existing
``data/mapped-import`` scene uses ``fixtures.mapped_import(window)``.
That helper opens the wizard, loads a bundled CSV and selects the claims
columns. It returns the wizard so you can change the selected tab.

See :doc:`screenshots/scenes` for other starting points. If you
need to open a new analysis tool, use ``show_tool(window, tool)``. Share
setup through fixtures so each scene can run on its own.

2. Find the Qt control
~~~~~~~~~~~~~~~~~~~~~~

Search for the visible label ``"Preview"`` in ``faslr/data.py``. Inside
``DataImportWizard`` you will find the line that adds the tab.

.. code-block:: python

   self.tab_container.addTab(self.preview_tab, "Preview")

Here ``self`` is the wizard. The tab container is a ``QTabWidget``, so
calling ``wizard.tab_container.setCurrentWidget(wizard.preview_tab)``
selects the preview and triggers the same refresh as a click.

3. Write the scene
~~~~~~~~~~~~~~~~~~

Add this function to ``docs/screenshots/scenes/importing.py``. That file
already imports everything the example uses.

.. code-block:: python

   @screenshot("data/import-preview")
   def import_preview(window: MainWindow):
       """Show the triangle preview before saving the import."""
       wizard = fixtures.mapped_import(window)
       wizard.tab_container.setCurrentWidget(wizard.preview_tab)
       return capture(window, dialog=wizard)

Pass the dialog to ``capture`` to show it centered over the main window.
Calling ``dialog.exec()`` would pause the script until someone closed it.
For two dialogs, see :doc:`screenshots/capture`.

Use a unique ``feature/name`` with lowercase letters, numbers and hyphens.
The renderer reserves the ``-dark`` suffix. For a new feature, create a
module under ``docs/screenshots/scenes/`` using the imports in a similar
module as a guide. The renderer discovers these modules automatically.

4. Check the result and include it in a page
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: shell

   make -C docs screenshots SCENE=data/import-preview

Check both PNGs under ``docs/_generated/screenshots/data/`` for clipped
labels, unexpected focus indicators and missing data. Then use the same
name in the page's reStructuredText source.

.. code-block:: rst

   .. screenshot:: data/import-preview
      :alt: Preview of paid and reported claims before saving the Auto BI import

Run ``make -C docs html SPHINXOPTS=-W`` and open
``docs/_build/html/index.html`` to review the page in both themes.
Commit the scene and the page together. Git ignores the generated files.

Common Qt operations
--------------------

.. list-table::
   :header-rows: 1

   * - Action
     - Python
   * - Click a button
     - ``button.click()``
   * - Check a box
     - ``checkbox.setChecked(True)``
   * - Enter text
     - ``line_edit.setText("Auto BI")``
   * - Select a dropdown option
     - ``combo.setCurrentText("Straight")``
   * - Switch to the second tab
     - ``tabs.setCurrentIndex(1)``
   * - Set a numeric value
     - ``spinbox.setValue(5)``
   * - Select the first table row
     - ``table.selectRow(0)``
   * - Resize the main window
     - ``window.resize(1400, 740)``
   * - Set the dialog size for a capture
     - ``capture(window, dialog, size=(620, 320))``

Keeping screenshots consistent
------------------------------

Use bundled sample data and fixed names, dates and selections. Avoid
sleeps, native file pickers, live services, real policyholder data and
personal file paths. The import fixture shows how to supply a file
without opening the operating system's file picker.

Each scene runs with light and dark Qt palettes. Qt renders at 2× pixel
density for high-resolution displays. Specify sizes in logical pixels so
the window layout stays the same when the pixel density changes.

Offscreen Qt lacks a desktop window manager, so the renderer draws a
consistent title bar using each window’s title. The standalone comic remains a chart.

The build runs Qt offscreen in a separate process with an isolated home,
temporary SQLite database, fixed scaling, locale and fonts. The application
source, sample data and templates are copied to a temporary workspace so
a developer's startup database is never opened. Sphinx copies the images
into the HTML output. Historical releases from before this pipeline still
need their original published assets.

Reproducing a release
---------------------

On Linux with Docker, run the following commands from the checked-out
revision. CI uses this environment to fix the Python, Qt, font and graphics
library versions. The container builds into the checkout as your user and
keeps its virtual environment separate.

.. code-block:: shell

   docker build --platform linux/amd64 -t faslr-docs - < docs/Dockerfile
   docker run --platform linux/amd64 --rm --user "$(id -u):$(id -g)" \
       -v "$PWD:/source" faslr-docs

Use a clean checkout when comparing versions. A native build on a different
operating system may render different pixels. Keep a copy of the HTML
artifact with the release for readers who want the published appearance
without rebuilding. The build needs access to packages unless they have
already been cached.

Reviewing changes
-----------------

The :doc:`Docs workflow <workflows>` generates the images twice and fails
if the results differ. On pull requests it also renders the base revision
when that revision contains the generator. Download the
``screenshot-comparison`` artifact, unpack it and open ``index.html``.
Click an image to inspect it at full size. A change between revisions
calls for review. It does not fail the build.

To compare two sets locally, pass the two screenshot directories and an
output directory to the report script.

.. code-block:: shell

   python3 docs/screenshots/compare.py /tmp/before docs/_generated/screenshots docs/_build/comparison

Screenshot code reference
-------------------------

.. toctree::
   :maxdepth: 1

   screenshots/directive
   screenshots/generation
   screenshots/scenes
   screenshots/capture
