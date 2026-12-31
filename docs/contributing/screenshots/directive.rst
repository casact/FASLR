The screenshot directive
========================

FASLR defines ``screenshot`` in ``docs/conf.py`` as an extension of the
Docutils ``Image`` directive. Use it in a page to display a pair of PNGs
created by the :doc:`generator <generation>`.

.. rst:directive:: .. screenshot:: feature/name

   Pass the registered :doc:`scene name <scenes>` without a directory
   prefix, file extension or ``-dark`` suffix. Include the feature name,
   such as ``analysis``. The directive sets the width to 100%.

   .. rst:directive:option:: alt: description

      The alt-text of the image.

Example
-------

.. code-block:: rst

   .. screenshot:: analysis/heatmap
      :alt: Heatmap of link ratios by accident year and development age

Change the documentation theme to see the image below switch palettes.
Click the image to enlarge it.

.. screenshot:: analysis/heatmap
   :alt: Heatmap of link ratios by accident year and development age

Light and Dark Mode Images
--------------------------

For HTML builds, ``Screenshot.run()`` prepares light and dark mode images. It does so by
first preparing metadata for the light-mode image. The dark-mode metadata is then prepared by copying the light-mode metadata and updating its uri and class.

.. list-table::
   :header-rows: 1

   * - Theme
     - File under ``docs/_generated/screenshots/``
     - CSS class
   * - Light
     - ``analysis/heatmap.png``
     - ``only-light``
   * - Dark
     - ``analysis/heatmap-dark.png``
     - ``only-dark``

.. literalinclude:: ../../conf.py
   :language: python
   :pyobject: Screenshot

For other output formats, the directive returns only the light image.
The HTML lightbox in ``docs/_static/lightbox.js`` opens the visible link's
target. It has no separate filename or theme setting.

Registration
------------

Sphinx calls ``setup(app)`` when it loads ``docs/conf.py``. The first call
registers the directive. The second schedules image generation before
Sphinx reads the pages.

.. literalinclude:: ../../conf.py
   :language: python
   :pyobject: setup
