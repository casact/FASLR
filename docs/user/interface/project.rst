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

Opening an older database
-------------------------

When you first open a database with the old country, state and line of
business structure, FASLR saves a backup next to the database with a
``.v0-….bak`` suffix and upgrades the original file. Keep the backup if you
need to return to the older application.

Countries and states become folders. Each line of business becomes a
segment. If a country or state owned views or indices, its folder also
contains a segment with the same name for that work. Views without a
project appear in **Unassigned views**.
