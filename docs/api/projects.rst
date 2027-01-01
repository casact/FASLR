Projects and data import
========================

Use the :doc:`project tree </user/interface/project>` to browse projects
by country, state and line of business.

Project explorer
----------------

.. autofunction:: faslr.connection.connect_db

.. autofunction:: faslr.connection.populate_project_tree

.. autoclass:: faslr.project.ProjectModel

.. autoclass:: faslr.project.ProjectDialog
   :members: validate_input

.. autoclass:: faslr.project.ProjectTreeView
   :members: open, get_uuid

Import workflow
---------------

The :doc:`import wizard </user/starting/tutorial/importing>` maps columns
and previews a triangle. On acceptance the data pane saves the view.

.. autoclass:: faslr.data.DataImportWizard
   :members: accept_import, reject_import

.. autoclass:: faslr.data.ImportArgumentsTab
   :members: load_file, smart_match, add_values_row, delete_values_row, clear_contents

.. autoclass:: faslr.data.TrianglePreviewTab
   :members: refresh_triangle

.. autoclass:: faslr.data.DataPane
   :members: add_record, save_to_db
