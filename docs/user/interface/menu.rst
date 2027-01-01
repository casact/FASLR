Main Menu
=========

The main menu is the set of dropdown menus right underneath the :doc:`Main Window <main>` title bar. These are used for managing database connections and configuring FASLR itself, such as modifying user settings. The menus are:

- File: Used to connect to databases, for creating new projects, and editing user settings.
- Edit: Used for clipboard operations, such as copying and pasting.
- Tools: Opens the reserving engine dialog.
- Help: Displays program information, such as version, and links to the `FASLR GitHub repository <https://github.com/casact/faslr>`_.

Reserving engine
----------------

Open **Tools → Select Engine** to view the available choices. Click a
radio button to select one option at a time. Closing the dialog discards
your selection. FASLR currently uses `chainladder-python
<https://github.com/casact/chainladder-python>`_ for all calculations.

.. screenshot:: project/engine
   :alt: Select Reserving Engine dialog listing chainladder-python, chainladder-r and trellis.
