Reserving methods
=================

Expected loss
-------------

The expected loss model uses separate :doc:`indexes <indexes>` for claims and
premium. Follow the calculation from the initial estimates to the
adjusted loss ratios and the incurred but not reported (IBNR) summary.

.. autoclass:: faslr.methods.expected_loss.ExpectedLossWidget

.. autoclass:: faslr.methods.expected_loss.ExpectedLossAprioriModel

.. autoclass:: faslr.methods.expected_loss.ExpectedLossRatioModel
   :members: compose_trend, calculate_loss_ratios, update_indexes

.. autoclass:: faslr.methods.expected_loss.ExpectedLossIBNRModel

Bornhuetter–Ferguson and Benktander
------------------------------------

.. autoclass:: faslr.methods.bornhuetter.BornhuetterWidget

.. autoclass:: faslr.methods.bornhuetter.BornhuetterIBNRModel

.. autoclass:: faslr.methods.benktander.BenktanderWidget

Tail analysis
-------------

The tail pane plots candidate fits. The configuration tabs control which
candidates are available for comparison.

.. autoclass:: faslr.tail.TailPane
   :members: update_plot, toggle_chart

.. autoclass:: faslr.tail.ConfigTab
   :members: add_candidate, remove_candidate
