Build and generation
====================

Both Make targets use ``generate()`` in ``docs/screenshots/generate.py``.
Run them from the repository root.

.. list-table::
   :header-rows: 1

   * - Command
     - How it reaches the generator
   * - ``make -C docs html``
     - The Makefile passes ``html`` to Sphinx. The
       :doc:`callback in conf.py <directive>` runs ``generate()`` when
       Sphinx emits ``builder-inited``, including on incremental builds.
   * - ``make -C docs screenshots``
     - The Makefile runs ``generate.py`` directly. The script reads
       ``SCENE`` from the environment and skips the HTML build.

Rendering one scene
-------------------

.. code-block:: shell

   make -C docs screenshots SCENE=analysis/heatmap

Make passes the scene name to this entry point in ``generate.py``.

.. literalinclude:: ../../screenshots/generate.py
   :language: python
   :start-at: if __name__ == "__main__":

.. py:function:: generate(selected="")

   Run ``render.py`` in a separate process for each theme, first light
   and then dark. Each process has a 180-second timeout. An empty name
   selects all scenes. An unknown name produces an error listing the
   registered scenes.

.. py:function:: prepare(work)

   Copy application code, icons, sample CSVs and the configuration template
   into a temporary directory. Return the environment for the renderer,
   including an isolated home directory, offscreen Qt and 2× scaling.
   If a new scene needs a bundled asset, check the file patterns here.

Validating and saving the output
--------------------------------

The generator checks that both runs produced the same nonempty set of
PNG paths and that each light and dark pair differs in file contents.
It then adds ``-dark`` to the dark filenames and copies changed files into
``docs/_generated/``.

A single-scene run leaves other files alone. A full run also removes
obsolete PNGs.

Comparing builds
----------------

.. py:function:: report(before, after, output)

   In ``docs/screenshots/compare.py``, match PNGs by relative path and
   compare their bytes. Write added, removed and changed images to a
   side-by-side report at ``output/index.html``. An empty ``after``
   directory raises an error.

The :doc:`Docs workflow <../workflows>` checks that repeated runs on the
same source are identical. The comparison report helps reviewers inspect
changes between different revisions.
