Contributing to the documentation
==================================

FASLR uses Sphinx to build the documentation from reStructuredText
(``.rst``) files in the `docs directory <https://github.com/casact/FASLR/tree/main/docs>`_.
To edit an existing page, follow its URL under ``docs/`` and replace
``.html`` with ``.rst``. For example, the source for this page is
``docs/contributing/documentation.rst``.

Adding a page
-------------

Create the ``.rst`` file alongside related pages. Add its name without the
extension to the parent page's ``toctree`` so readers can find it in the
navigation. For example, this page appears as ``documentation`` in the
``toctree`` in ``docs/contributing/index.rst``.

To link to this page from a neighboring page, use the ``doc`` role.

.. code-block:: rst

   See :doc:`documentation` for the docstring guidelines.

For instructions on adding light and dark images, see :doc:`screenshots`.

NumPy-style docstrings
----------------------

Use **NumPy style** for Python docstrings throughout FASLR, including
tests and fixtures. Start each function or method with a short sentence
that describes what it does. For multiline docstrings, put the opening
``"""`` on its own line and start the summary on the next line. Ruff
checks this layout with rule ``D213``. Keep one-line docstrings inline.
Leave a blank line before each section and
underline its heading with hyphens.

Here is the ``subset_dict`` function from ``faslr/utilities/collections.py``.

.. literalinclude:: ../../faslr/utilities/collections.py
   :pyobject: subset_dict
   :language: python

* **Parameters** — List arguments in signature order, omitting ``self``
  and ``cls``. Write ``name : type``, then indent the description by four
  spaces. Mark optional arguments with ``, optional`` and explain defaults,
  units and constraints that affect the caller.
* **Returns** — Give the result type and indent its description. Omit
  this section when the function only returns ``None``.
* **Yields** — For generators and fixtures that use ``yield``, describe
  the type and meaning of each yielded value here.
* **Raises** — Name each exception the caller may need to handle and
  explain what triggers it.

Keep the docstring and type annotations consistent. For example, a
``float`` annotation alone cannot tell a reader whether to pass a 5% trend
as ``0.05`` or ``5``. State the expected units in the parameter description.

Adding an API entry
-------------------

For a public function or class, choose the relevant topic in the
:doc:`/api/index`. Add an ``autofunction`` or ``autoclass`` directive
to its source file under ``docs/api/``. These examples show how
:func:`~faslr.utilities.collections.subset_dict` and
:class:`~faslr.hierarchy.ProjectStore` appear in the reference.

.. code-block:: rst

   .. autofunction:: faslr.utilities.collections.subset_dict

   .. autoclass:: faslr.hierarchy.ProjectStore
      :members: contents, save, delete, edit

Sphinx imports the object with autodoc and formats its NumPy docstring
with Napoleon. Keep parameter and result descriptions in the Python
source. Use the topic page for examples and links to related workflows.
Only include modules that are safe to import during a documentation build.

Document each object in one place. Link to it elsewhere with a Python
role such as ``:func:`` or ``:class:``. For a new topic, add the page to
the API index's table of contents and give it a navigation link.

Previewing your changes
-----------------------

From the repository root, run the following command with Python 3.14
and ``uv`` installed.

.. code-block:: shell

   make -C docs html SPHINXOPTS=-W

The build generates the screenshots and renders the HTML. Setting
``SPHINXOPTS=-W`` tells Sphinx to treat warnings as errors. Open
``docs/_build/html/index.html`` in a browser and follow the navigation
to your page. See :doc:`workflows` for the checks that run on pull requests.
