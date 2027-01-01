Window and dialog capture
=========================

Use ``capture()`` from ``docs/screenshots/window.py`` as the return value
of a :doc:`scene <scenes>`. It returns a Qt pixmap. The renderer handles
the filename and saves the image.

.. py:function:: capture(window, dialog=None, size=None, *, alongside=None)

   Show the active widget, process pending Qt events, clear focus and
   capture the framed main window. When a dialog is supplied, dim the
   workspace and draw the dialog over it.

   :param window: The main window passed to the scene.
   :param dialog: The foreground widget to center over the workspace.
   :param size: Optional ``(width, height)`` in logical pixels. This sizes
      the dialog if supplied, otherwise the main window.
   :param alongside: A second widget to place to the left of the dialog.
   :returns: A ``QPixmap`` containing the complete composition.
   :raises ValueError: A framed dialog extends outside the main window.

Capturing two dialogs
---------------------

The custom link ratios scene opens the available averages, then creates
the Add Average form without calling ``exec()``. That lets the scene fill
in the form while keeping the first dialog visible.

.. literalinclude:: ../../screenshots/scenes/development.py
   :language: python
   :start-at: @screenshot("analysis/custom-ldfs")
   :end-at: alongside=averages)

.. screenshot:: analysis/custom-ldfs
   :alt: Available averages beside the Add Average form for a five-year straight average

If the dialogs do not fit, call ``window.resize(width, height)`` before
``capture()``. Allow room for both frames and the 24-pixel gap.

Window decorations and color
----------------------------

.. py:function:: framed(widget, *, dialog=False)

   Grab the widget and draw a border, title bar and window controls.
   Qt's offscreen platform has no desktop window manager to provide them.
   Set ``dialog=True`` for the smaller set of controls.

.. py:class:: DarkFusion

   Provide a dark standard palette when FASLR resets the application
   palette. During the dark run, ``render.py`` also overrides Qt's reported
   color scheme so the application selects its dark icons and colors.
