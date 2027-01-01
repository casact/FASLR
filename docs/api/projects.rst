Projects and data import
========================

A segment owns data views through its persistent ID. A folder determines
where the segment appears in the :doc:`project tree </user/interface/project>`.
Moving a segment changes its folder and preserves its ID.

Create and move a segment
-------------------------

This example uses a temporary SQLite file. It creates a segment at the top
level, moves it into a folder and checks the stored relationship.

.. code-block:: python

   from pathlib import Path
   from tempfile import TemporaryDirectory

   from faslr.project.hierarchy import ProjectStore

   with TemporaryDirectory() as directory:
       store = ProjectStore(Path(directory) / "example.db", create=True)
       try:
           auto = store.save("segment", "Auto injury")
           folder = store.save("folder", "Personal Lines")
           store.save("segment", "Auto injury", parent_id=folder, item_id=auto)
           folders, segments = store.contents()
           assert segments[0].segment_id == auto
           assert segments[0].folder_id == folder
       finally:
           store.engine.dispose()

Storage and queries
-------------------

.. autoclass:: faslr.project.hierarchy.ProjectStore
   :members: contents, save, delete, edit

.. autofunction:: faslr.project.queries.segment_views

.. autofunction:: faslr.connection.connect_db

Project explorer
----------------

.. autofunction:: faslr.connection.populate_project_tree

.. autoclass:: faslr.project.ProjectModel
   :members: load, folder_paths

.. autoclass:: faslr.project.ProjectDialog
   :members: save

.. autoclass:: faslr.project.ProjectTreeView
   :members: open_segment, refresh, show_menu, delete_item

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
