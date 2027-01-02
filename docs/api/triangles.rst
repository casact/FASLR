Triangles and sample data
=========================

From claims to ultimate losses
------------------------------

This example fits a chain ladder model to the paid claims column of the
XYZ sample. It runs without a database or a desktop window.

.. code-block:: python

   import chainladder as cl

   from faslr.utilities.accessors import get_column
   from faslr.utilities.chainladder import table_from_tri
   from faslr.utilities.sample import load_sample

   triangle = load_sample("xyz")
   paid = get_column(triangle, "Paid Claims", lob=None)
   model = cl.Chainladder().fit(paid)
   summary = table_from_tri(model)
   print(summary.head(2))

For accident year 1999, the latest paid amount is 24,817 and the estimated
ultimate is about 24,908.31. The difference is the model's estimate of
future payments for that year.

Sample datasets
---------------

.. autofunction:: faslr.utilities.sample.load_sample

Use a key on the left as the argument to ``load_sample``. The value on
the right identifies the CSV in ``faslr/samples/``.

.. literalinclude:: ../../faslr/utilities/sample.py
   :language: python
   :start-at: samples = {
   :end-at: }

ABC Insurance assumptions
-------------------------

The fictional ABC Insurance portfolio is a starting point for a synthetic
sample. The current demo database still uses the existing tutorial data.
The assumptions are illustrative and have not been calibrated to market data.

In ``faslr.samples.db.assumptions``, ``PORTFOLIO`` groups two personal auto
coverages on the same vehicles and a smaller commercial fleet. Compare
property damage with bodily injury to study short and long settlement times.
Count the personal auto vehicles only once when measuring fleet size.

For example, the 2013 personal auto injury coverage has 100,000 vehicle-years
at $310 each. At 0.012 claims per vehicle-year and $16,000 per claim, expected
losses are $19.2 million on $31 million of earned premium.

The three segments share a synthetic annual scenario. Starting in 2014,
multiply each prior year's level by one plus its change in ``ANNUAL_TRENDS``.
For example, the 2020 scenario reduces insured vehicle-years by 1% and
claims per vehicle-year by 18%. In 2021 severity rises 10% while premium
rates stay flat. Rate increases catch up in later years.

.. autoclass:: faslr.samples.db.assumptions.AnnualTrend

.. autoclass:: faslr.samples.db.assumptions.SegmentAssumptions

Demo database
-------------

Use ``load_sample`` to work directly with a triangle in memory. For a
desktop demo that needs saved views and indexes, select the sample
database before creating the window. The project tree and data views both
use the active path in ``faslr.database.core.db``. This overrides the startup choice
for the current process without editing the configuration file.

.. code-block:: python

   from faslr.demos.sample_db import set_sample_db

   set_sample_db()

.. autofunction:: faslr.demos.sample_db.set_sample_db

Column selection
----------------

Pass ``lob=None`` to keep all rows, as in the XYZ example above.
For a triangle indexed by insurer and line of business, pass a line
code to keep each matching insurer as a separate row.

.. code-block:: python

   import chainladder as cl

   from faslr.utilities.accessors import get_column

   claims = cl.load_sample("clrd")
   other_liability = get_column(claims, "IncurLoss", lob="othliab")
   assert list(other_liability.columns) == ["IncurLoss"]
   assert set(other_liability.index["LOB"]) == {"othliab"}

.. autofunction:: faslr.utilities.accessors.get_column

Model results
-------------

.. autofunction:: faslr.utilities.chainladder.table_from_tri

Triangle display
----------------

.. autoclass:: faslr.triangle_model.TriangleModel

.. autoclass:: faslr.triangle_model.TriangleView
   :members: contextMenuEvent

For the corresponding desktop workflow, see :doc:`/user/interface/analysis`.
