UI Components
=============

Main window
-----------

.. screenshot:: project/main-window
   :alt: FASLR main window with the project tree on the left and analysis tabs on the right.

.. autoclass:: faslr.__main__.MainWindow
   :members: remove_tab, apply_color_scheme, show_from_tray

Use these attributes to access the main parts of the window.

.. list-table::
   :header-rows: 1

   * - Attribute
     - Role
   * - ``menu_bar``
     - Opens dialogs and provides project actions.
   * - ``project_pane``
     - Displays folders and segments in a :class:`~faslr.project.ProjectTreeView`.
   * - ``analysis_pane``
     - Holds the tabs opened by :func:`~faslr.utilities.gui.open_item_tab`.

Dialogs
-------

.. screenshot:: project/connection
   :alt: Connection dialog with Create new database selected and OK and Cancel buttons.

.. autoclass:: faslr.database.connection.ConnectionDialog
   :members: make_connection, create_new_db

.. screenshot:: project/settings
   :alt: Settings dialog with categories on the left and startup options on the right.

.. autoclass:: faslr.settings.SettingsDialog

For project setup and data import, see :class:`~faslr.project.ProjectDialog`
and :class:`~faslr.data.DataImportWizard`.

.. screenshot:: project/engine
   :alt: Select Reserving Engine dialog with all three options unselected.

.. autoclass:: faslr.engine.EngineDialog

Shared controls
---------------

.. autoclass:: faslr.common.button.AddRemoveButtonWidget

In the tail analysis pane, :class:`~faslr.tail.ConfigTab` places this
control in the upper-right corner of the tab bar. It connects
``add_remove_btns.add_btn`` and ``add_remove_btns.remove_btn`` to the
actions that add and remove tail candidates.

Standalone demos
----------------

.. autoclass:: faslr.country.CountryTab

   Run ``python -m faslr.demos.country_demo`` to see the tab. The project
   tree uses folders and segments and does not require a country.
