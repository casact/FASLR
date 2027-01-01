Development factors
===================

The :doc:`development table </user/methods/development/development>`
displays observed link ratios, averages and selected loss development
factors (LDFs). To follow an exclusion, start with
:meth:`~faslr.factor.FactorModel.toggle_exclude` and then inspect
:meth:`~faslr.factor.FactorModel.recalculate_factors`.

Factor table
------------

.. autoclass:: faslr.factor.FactorModel
   :members: toggle_exclude, recalculate_factors, get_display_data

.. autoclass:: faslr.factor.FactorView
   :members: process_double_click, custom_menu_event

Available averages
------------------

.. autoclass:: faslr.factor.LDFAverageModel
   :members: add_average

.. autoclass:: faslr.factor.LDFAverageBox
   :members: set_dimensions

Shared selection logic
----------------------

The ratio selection model supports averaging and manual selections in
loss models. Its downstream models receive updates when selections change.

.. autoclass:: faslr.common.model.FSelectionModel
   :members: calculate_average, calculate_averages, select_average_row, add_downstream_model, update_downstream_models
