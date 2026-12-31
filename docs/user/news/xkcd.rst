Introducing xkcd Charts
=======================

April 1, 2025

.. note:: The illustrations below are recreated with the version of FASLR used to build these docs.

I am pleased to announce that this special release of FASLR introduces `xkcd <https://xkcd.com/>`_ charts to brighten up your day. I know reserving might not be the most exciting part of actuarial science, as illustrated by this graph:

.. screenshot:: analysis/rotation
   :alt: Health falls sharply on the first day of a reserving rotation
   :align: center

...which is why I have made it my mission to make reserving more exciting for those students awaiting greener pastures in predictive modeling or economic capital modeling. I'm already getting positive feedback as evidenced by this testimonial, which indicates that we're moving in the right direction:

.. epigraph::

   When I learned that I would be starting my reserving rotation, my heart sank. I have had it up to here with these goddamn triangles! Man, if I were going to be spending all day staring at a computer screen, I would have gone into investment banking instead...or maybe I would have just done LeetCode and gotten a job as a software engineer at a FAANG or something. At least then I'd have an equity stake.

   I was about to give up all hope...but when I heard FASLR was coming out with xkcd  charts, I realized that everything would be okay.

   -- April Fuhlz, Actuarial Analyst


Yeah. I hear you. Well the good news is that introducing `xkcd-style charts <https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.xkcd.html>`_ is as easy as a flip of the switch, turning this:

.. screenshot:: analysis/tail-regular
   :alt: Tail development curve with standard plotting style
   :align: center

|br|
...into this!

.. screenshot:: analysis/tail-xkcd
   :alt: The same tail development curve with xkcd styling
   :align: center

|br|
...and this!

.. screenshot:: analysis/tail-regression
   :alt: Tail regression in xkcd style
   :align: center


|br|
To turn on xkcd charts, go to the settings menu, navigate to plots, and select the xkcd option:

.. screenshot:: project/plot-settings
   :alt: Plot settings offering Regular and xkcd styles
   :align: center


|br|
To go back, click on the "Regu-, nah you're not gonna do that.

Enjoy!

.. epigraph::
   If you are new to FASLR, it stands for "Free Actuarial System for Loss Reserving." The source code can be found on the `CAS GitHub <https://github.com/casact/FASLR>`_. For those interested in seeing what FASLR can do, check out the :doc:`gallery <../../gallery/index>`. If you would like to contribute, check out the :doc:`Contributing Guide <../../contributing/index>`. Otherwise, visit the `Development Blog <https://genedan.com>`_ for further updates.

.. |br| raw:: html

      <br>
