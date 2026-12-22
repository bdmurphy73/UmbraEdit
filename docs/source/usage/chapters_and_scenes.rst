.. _docs_usage_headings:

*******************
Chapters and Scenes
*******************

.. _Markdown: https://en.wikipedia.org/wiki/Markdown

Since UmbraEdit uses a plain text format, the structure of your novel must follow a certain set
of simple rules. For documents in a **Novel** type root folder, it is the heading that determines
if the document is a chapter or a scene.

The formatting of headings is based on Markdown_. A heading is indicated by a line starting with
one or more ``#`` characters. It accepts up to four of these. You can use multiple headings in the
same document, but it is the **first heading** that determines which icon and information is
displayed in the project tree.

.. note::

   You can use the same heading levels for your notes in the other root folders, but they aren't
   treated as chapters or scenes, so there you are free to use them as you want.


.. _docs_usage_headings_levels:

Heading Levels
==============

.. figure:: images/fig_heading_levels.png

   An illustration of how heading levels correspond to the novel structure.

Four levels of headings are understood for novel documents. You can pick and choose from these as
you want, but if your story has chapters, you should use these headings to indicate them. If you
also add scene headings, you have better control of how your scene separators are formatted in your
manuscript. The chapter and scene headings are also displayed in the **Novel View** and
**Outline View**.

``# Title Text``
   **Level 1 — Partition.** Starts a new partition ("Part 1", "Part 2", acts, etc.). You can hide
   partition headings in the manuscript build so they don't appear in output.

``## Chapter Title``
   **Level 2 — Chapter.** Starts a new chapter. Chapter numbers can be inserted automatically when
   building the manuscript, so you don't need to include them in the title.
   See :ref:`docs_ui_manuscript_formatting_head_numbers`.

``### Scene Title``
   **Level 3 — Scene.** Starts a new scene. Scene numbers or separators can be inserted
   automatically. Use the title as a working title for your scenes (a minimal title is required).

``#### Section Title``
   **Level 4 — Section.** Starts a new section within a scene. Can be replaced by separators or
   ignored in the manuscript build. Use it to split scenes into chunks or separate documents.

**Alternative Headings (``!`` modifier)**

For levels 1–3, adding a ``!`` modifies the heading's meaning for manuscript build only:

``#! Title Text``
   **Title page heading.** Tells the Manuscript Build that this level-1 heading is the novel's main
   title (e.g., for the cover page). Styled independently from partition titles.
   See :ref:`docs_usage_front_back_matter_title`.

``##! Chapter Title``
   **Unnumbered chapter.** Excludes this chapter from automatic chapter numbering. Useful for
   prologues, epilogues, interludes.
   See :ref:`docs_usage_front_back_matter_unnumbered`.

``###! Scene Title``
   **Soft scene break.** Formatted differently in the Manuscript Build — intended for "soft" scene
   breaks (time passes, POV shifts) vs. "hard" breaks (location change, time jump).
   See :ref:`docs_ui_manuscript_formatting_head_hard_soft`.

.. note::

   The space after ``#`` or ``!`` is mandatory. The editor changes colour and font size when the
   heading is correctly formatted.

Page breaks can be automatically added before titles, partitions, chapters, and scenes from the
**Manuscript Build** tool for formats that support them. For manual page breaks, see
:ref:`docs_usage_formatting_breaks`.

.. note::

   When you build a manuscript, heading levels in your document are **promoted** by one level
   (level 2 → level 1 in output, etc.). See :ref:`docs_ui_manuscript_formatting_head_promote`.


Multiple Headings per Document
==============================

You can use multiple headings in a single document. For example, a document might contain:

.. code-block:: md

   ## Chapter 3: The River

   ### Scene 1: Dawn

   The mist hung low over the water...

   ### Scene 2: Midday

   By noon the sun had burned through...

   #### Section A: The Crossing

   The ferry was waiting...

   #### Section B: The Attack

   Arrows whistled from the bank...

The **first heading** determines the document's icon in the project tree. Subsequent headings
create the internal structure.

You can also split a document by its headings (right-click → **Split Document**) or merge multiple
documents (select → right-click → **Merge Documents**). See :ref:`docs_ui_split_merge`.


Next Steps
==========

- :ref:`docs_ui_manuscript` — Manuscript Build tool
- :ref:`docs_ui_manuscript_formatting` — Formatting headings, numbers, separators
- :ref:`docs_ui_split_merge` — Splitting and merging documents