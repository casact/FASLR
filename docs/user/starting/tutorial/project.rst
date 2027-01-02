Creating a Segment
==================

A segment is a group of claims you want to analyze together. Start with a
single segment and add folders later if you need them.

#. :doc:`Connect to a database <connecting>`.
#. Choose **File → New Segment** or press **Ctrl+N**.
#. Enter a name such as **Personal Auto BI**. Leave **Folder** set to
   **Top level** and select **Create**.

   .. screenshot:: project/new-segment
      :alt: Personal Auto BI with Top level selected

#. Double-click the segment in the :doc:`project tree <../../interface/project>`
   to :doc:`import data <importing>`. A new segment starts with an empty list
   of data views.

To organize the segment later, choose **File → New Folder** and create
**Personal Lines**. Right-click that folder and choose **New Folder** to
create **California** inside it. Right-click **Personal Auto BI**, choose
**Rename or Move…**, select **Personal Lines / California** and click
**Save**. To move it back out, choose **Top level** in the same dialog.

.. screenshot:: project/move-segment
   :alt: Moving Personal Auto BI into Personal Lines and California

How different insurers organize the Project Tree
------------------------------------------------

Start with the group of claims you want to analyze separately. Make that
group a **segment** and use **folders** to help you find it. A folder can contain
both segments and other folders. In FASLR, double-click a segment to open it.

.. role:: folder-key
.. role:: segment-key

.. |tree-key| replace:: **Project Tree** :folder-key:`Folder` :segment-key:`Segment`

.. tab-set::

   .. tab-item:: Personal lines

      **State → Product → Coverage**

      A personal lines insurer might review one state at a time and
      select different development patterns for bodily injury and
      property damage claims.

      .. container:: segment-tree tutorial-tree

         |tree-key|

         * **California**

           * **Auto**

             * Bodily injury
             * Property damage

         * **Texas**

           * **Motorcycle**

             * Bodily injury
             * Property damage

      To try this under **Personal Lines**, right-click **California**
      and choose **New Folder**. Name it **Auto**. Use **Rename or Move…**
      on **Personal Auto BI** to rename it **Bodily injury** and move it
      into **Personal Lines / California / Auto**. Its saved views move
      with it. Right-click **Auto** and choose **New Segment** to add
      **Property damage**.

   .. tab-item:: Commercial lines

      **Product → Coverage → Optional region**

      A commercial insurer reviews bodily injury claims separately for
      the East and West regions but reviews property damage nationally.

      .. container:: segment-tree tutorial-tree

         |tree-key|

         * **Fleet Auto**

           * **Bodily injury**

             * East
             * West

           * Property damage

      Under **Fleet Auto**, create a **Bodily injury** folder and add
      **East** and **West** as segments inside it. Then right-click
      **Fleet Auto** and choose **New Segment**. Name it **Property damage**.
      It appears alongside the **Bodily injury** folder.

   .. tab-item:: Reinsurance

      **Treaty → Loss layer → Treaty year**

      A reinsurer might review each layer of a property excess of loss
      treaty separately and keep successive treaty years together.

      .. container:: segment-tree tutorial-tree

         |tree-key|

         * **Property XL**

           * **$1M xs $1M**

             * 2025
             * 2026

           * **$3M xs $2M**

             * 2025
             * 2026

      Create a folder for each layer, then add **2025** and **2026**
      as segments inside each folder. The two **2026** segments have
      separate data views, even though they share a name.

Folders do not combine losses across segments. If you want to analyze a
group of claims together, :doc:`import the data <importing>` into one
segment.
