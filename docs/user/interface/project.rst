Project Tree
============

The **Segments** pane on the left of the :doc:`main window <main>` lists
the segments in the connected database. Each segment owns its data views.
Double-click a segment to open its tab or return to a tab you already opened.

.. screenshot:: project/main-window
   :alt: Personal Lines folders and a top-level Workers compensation segment

Folders are optional. You can organize segments by product, geography,
team or any other grouping, and leave other segments at the top level.
Expanding a folder shows its contents. Grouping segments does not combine
their losses.

* Choose **File → New Segment** or **File → New Folder** to start at
  the top level. Right-click a folder to create an item inside it.
* Right-click an item and choose **Rename or Move…** to change its name
  or location. Moving a folder moves its contents with it. Segment IDs,
  data views and indices stay the same.
* Choose **Delete…** to remove an empty folder or an unused segment.
  Close the segment's tabs first. FASLR prevents deletion if the segment
  owns data views or indices.

Database compatibility
----------------------

Databases created with the earlier country, state and line of business
hierarchy cannot be opened here. Create a new database in a separate file
and import your source data. Keep the original file for use with the earlier
application.
