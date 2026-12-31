Importing Data
==============

Double-click a segment in the project tree to open its data tab. Only views belonging to that segment appear here.

.. screenshot:: data/empty-views
   :alt: Empty segment data tab with the Upload button

To upload data, click on the **Upload** button in the upper right-hand corner of the segment data tab. This will activate an import wizard, which you can use to upload a CSV file.

.. screenshot:: data/import-wizard
   :alt: Import wizard before choosing a CSV file

To upload a CSV file, click the **Upload File** button. Right now, FASLR only accepts data that conform to the way the chainladder-python package accepts tabular data. For guidelines on how to format the source data, see chainladder `tutorial on triangles <https://chainladder-python.readthedocs.io/en/latest/tutorials/triangle-tutorial.html>`_.

.. screenshot:: data/mapped-import
   :alt: Mapping accident year, calendar year, paid and reported claims

Assuming you did that correctly, you should see the data views pane populated with an entry after you press the **OK** button.

.. screenshot:: data/saved-views
   :alt: Auto BI listed in the segment data tab

To see the triangle contained in this view, double click the entry in the table, and a new tab will open up, displaying the triangle data:

.. screenshot:: data/imported-triangle
   :alt: Imported Auto BI paid loss triangle