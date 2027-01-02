Shared utilities
================

Data preparation
----------------

Use ``subset_dict`` to put index metadata in display order. For example,
select the name and ID while leaving out the description.

.. code-block:: python

   from faslr.utilities import subset_dict

   metadata = {"ID": 42, "Name": "Premium trend", "Description": "Annual change"}
   columns = [
       "Name",
       "ID",
   ]
   assert list(subset_dict(metadata, columns)) == columns

.. autofunction:: faslr.utilities.collections.subset_dict

The development table uses ``df_set_false`` to track excluded link ratios.
A missing observation starts with the same exclusion flag as an observed
value. The original triangle still distinguishes missing values from zeros.

.. autofunction:: faslr.utilities.dataframe.df_set_false

Heatmap colors
--------------

The development table uses the link ratio heatmap to color cells.
The parser extracts the stylesheet and maps its rules to triangle positions.

.. autofunction:: faslr.utilities.style_parser.parse_styler

.. autofunction:: faslr.utilities.style_parser.extract_style

.. autofunction:: faslr.utilities.style_parser.extract_color_mappings

Analysis tabs
-------------

.. autofunction:: faslr.utilities.gui.open_item_tab

SQLite connections
------------------

Importing ``faslr.utilities`` registers a listener on SQLAlchemy's
``Engine`` class. Each new SQLite connection enforces foreign keys, so
inserting a row that references a missing parent raises
``sqlalchemy.exc.IntegrityError``. SQLAlchemy calls the listener before
the connection is handed to the application. Calling it manually during
a transaction can commit pending changes.

.. autofunction:: faslr.utilities.set_sqlite_pragma
