Scenes and fixtures
===================

A scene prepares one image. A fixture prepares a starting point that
several scenes can share. The renderer supplies the main window and
handles saving the result.

Registering a scene
-------------------

.. py:decorator:: screenshot(name)

   Register a function under a unique ``feature/name`` in
   ``docs/screenshots/scenes/__init__.py``. Each part accepts lowercase
   letters, digits and hyphens. The suffix ``-dark`` is reserved for the
   generator. Invalid or duplicate names raise ``ValueError``.

.. literalinclude:: ../../screenshots/scenes/development.py
   :language: python
   :start-at: @screenshot("analysis/heatmap")
   :end-at: return capture(window)

The Python decorator registers the function that creates the image.
The :doc:`reStructuredText directive <directive>` uses the same name to
display that image in a page.

.. py:function:: discover()

   Import the modules in ``docs/screenshots/scenes/`` and return the
   mapping of names to functions. Registration happens during import,
   so create widgets inside the scene function.

.. py:function:: render(name, scene)

   In ``docs/screenshots/render.py``, reset the random seeds and database
   connection state, then pass a fresh ``MainWindow`` to the scene.
   The scene returns a ``QPixmap`` from :doc:`capture <capture>` or a
   Matplotlib ``Figure`` for a standalone chart. The renderer saves the
   result and closes the windows.

Choosing a fixture
------------------

These helpers live in ``docs/screenshots/fixtures.py``. Choose the one
closest to the state you want. For example, ``mapped_import(window)``
already opens the wizard, so there is no need to call ``import_wizard()``
first.

.. list-table::
   :header-rows: 1

   * - Helper
     - Result
   * - ``project_tree(window)``
     - Returns the filled New Project dialog for a temporary database.
   * - ``workspace(window)``
     - Selects Personal Auto BI in the populated tree.
   * - ``empty_views(window)``
     - Opens that project and returns its empty data pane.
   * - ``import_wizard(window)``
     - Returns the blank import wizard.
   * - ``mapped_import(window)``
     - Returns the wizard with paid and reported claims mapped.
   * - ``saved_views(window)``
     - Saves the import with fixed timestamps and returns the reopened pane.
   * - ``development_fixture(window)``
     - Returns the paid development tab with sized factor columns.
   * - ``show_tool(window, tool)``
     - Adds an existing widget as a tab and selects it.

For an example of loading a CSV without opening a native file picker,
see how the import fixture supplies a fixed path to the wizard.

.. literalinclude:: ../../screenshots/fixtures.py
   :language: python
   :pyobject: mapped_import
