Indexes and trends
==================

Adjust amounts to a common year
-------------------------------

Pass annual changes as decimal rates. In this example the 2024 amount
increases by 5% in 2025 and 10% in 2026. The combined factor is
``1.05 × 1.10 = 1.155``.

.. code-block:: python

   from faslr.index.index import FIndex

   trend = FIndex(
       origin=[
           2024,
           2025,
           2026,
       ],
       changes=[
           0.0,
           0.05,
           0.10,
       ],
   )
   print(trend.df)

The factors for 2024, 2025 and 2026 are 1.155, 1.10 and 1.00, respectively.
Use :meth:`~faslr.index.index.FIndex.apply_matrix` to calculate adjustments
to each possible target year.

Index calculations
------------------

.. autoclass:: faslr.index.index.FIndex
   :members: df, factors, matrix, relative_index, apply_matrix, compose, get_index_from_id

.. autofunction:: faslr.index.index.calculate_index_factors

Index inventory
---------------

.. autoclass:: faslr.index.index.IndexInventory
   :members: validate_indexes, add_indexes

Sample database indexes
-----------------------

The sample database stores rate changes, loss trends and tort reform
adjustments as separate indexes. Each annual change links to its parent
index by ID. The generator commits all three indexes together.

.. autoclass:: faslr.samples.xyz_expected_loss.SampleIndex

.. autofunction:: faslr.samples.db.index.insert_index
