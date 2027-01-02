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

   from faslr.project.manager import ProjectManager

   with TemporaryDirectory() as directory:
       manager = ProjectManager(Path(directory) / "example.db", create=True)
       try:
           auto = manager.save("segment", "Auto injury")
           folder = manager.save("folder", "Personal Lines")
           manager.save("segment", "Auto injury", parent_id=folder, item_id=auto)
           folders, segments = manager.contents()
           assert segments[0].segment_id == auto
           assert segments[0].folder_id == folder
       finally:
           manager.database.close()

Storage and queries
-------------------

.. autoclass:: faslr.project.manager.ProjectManager
   :members: contents, save, delete, write_transaction

Use ``closing`` to close the session and dispose of its engine after a query.

.. code-block:: python

   from contextlib import closing

   from sqlalchemy import select

   from faslr.database.connection import FaslrConnection
   from faslr.database.schema import SegmentTable

   with closing(FaslrConnection("sample.db")) as db:
       names = db.session.scalars(select(SegmentTable.name))
       print(names.all())

.. autoclass:: faslr.database.connection.FaslrConnection
   :members: close

.. autofunction:: faslr.project.queries.segment_views

.. autofunction:: faslr.database.core.get_startup_db_path(config_path=CONFIG_PATH)

Project and index queries share the active project's engine. Open a separate
session for each operation with ``with manager.database.session() as session``.
Only the owner closes the database manager.

.. autoclass:: faslr.database.DatabaseManager
   :members: close

.. autofunction:: faslr.database.core.set_db

Project explorer
----------------

.. autofunction:: faslr.database.connection.populate_project_tree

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
