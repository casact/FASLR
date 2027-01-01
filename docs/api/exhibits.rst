Exhibits
========

The :doc:`exhibit builder </user/exhibit/index>` combines columns from
fitted models. Use the column helpers to trace where values come from
and the table classes to follow changes in the preview.

Column values and labels
------------------------

.. autofunction:: faslr.exhibit.fetch_column_data

.. autofunction:: faslr.exhibit.find_column_position

.. autofunction:: faslr.exhibit.get_item_labels

Builder and preview
-------------------

.. autoclass:: faslr.exhibit.ExhibitBuilder

.. autoclass:: faslr.exhibit.ExhibitModel
   :members: insertColumn, setData

.. autoclass:: faslr.exhibit.ExhibitView
   :members: insertColumn
