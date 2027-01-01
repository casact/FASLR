:html_theme.sidebar_secondary.remove:

Free Actuarial System *for Loss Reserving*
==========================================

Explore loss triangles, compare actuarial methods, and manage reserve reviews in an open-source desktop application.

.. container:: home-actions

   :doc:`Get started <user/starting/install>`
   :doc:`User guide <user/index>`
   :doc:`Explore features <gallery/index>`

.. raw:: html
   :file: loss-triangle.svg

.. only:: html

   .. container:: feature-tour

      .. raw:: html

         <div class="tour-actions">
           <button class="tour-back" type="button">← Back to home</button>
           <div class="tour-controls">
             <button type="button" aria-label="Previous feature">←</button>
             <span class="tour-count"></span>
             <button type="button" aria-label="Next feature">→</button>
           </div>
         </div>

      .. container:: feature-slide

         .. rubric:: Estimate Ultimate Losses

         Conduct reserve analyses using deterministic and stochastic models offered by the `chainladder-python <https://chainladder-python.readthedocs.io/>`_ package.

         .. screenshot:: analysis/chain-ladder
            :alt: Chain ladder table with link ratios, factor selections and ultimate losses

      .. container:: feature-slide

         .. rubric:: Flexible Segmentation

         Explore how different insurers could organize projects by geography, coverage, operating unit, or layer. The current project tree uses country, state, and line of business.

         .. raw:: html

            <div class="segment-example">
              <div class="segment-demo">
                <div class="segment-trees"></div>
              </div>
            </div>

      .. container:: feature-slide

         .. rubric:: Retrospective Studies

         Historical premiums, losses, and prior selections are stored in a database. These can be retrieved at a later date to conduct actual vs. expected and portfolio monitoring studies.

         .. raw:: html
            :file: retrospective.html

      .. container:: feature-slide

         .. rubric:: Triangle Diagnostics

         Diagnostics test whether assumptions are violated prior to modeling.

         .. screenshot:: analysis/mack-diagnostics
            :alt: Mack development and valuation correlation test results

      .. container:: feature-slide

         .. rubric:: Triangle Manipulation

         Toggle between incremental and cumulative triangles, view link ratios, and analyze heatmaps using the underlying `chainladder <https://chainladder-python.readthedocs.io/>`_ package.

         .. screenshot:: analysis/heatmap
            :alt: A heatmap of link ratios by accident year and development age

      .. container:: feature-slide

         .. rubric:: Custom Link Ratio Patterns

         Choose between volume-weighted, straight, medial, and geometric averages. You can also import averages from external sources and studies.

         .. screenshot:: analysis/custom-ldfs
            :alt: A five-year straight average beside the available volume-weighted averages

.. toctree::
   :hidden:
   :maxdepth: 1
   :caption: Sections:

   user/index
   contributing/index
   api/index
   gallery/index
