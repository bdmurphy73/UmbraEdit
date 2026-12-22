.. _docs_usage_front_back_matter:

*********************
Front and Back Matter
*********************

Front and back matter documents go before and after your main story text. They include pages like
the cover page, table of contents, dedication, prologue, epilogue, acknowledgments, etc.

UmbraEdit handles these through two systems:

1. **Title page & unnumbered chapters** — Regular Novel documents with special heading markers
2. **Page Types system** — Structured pages (copyright, dedication, TOC, etc.) with fields and
   templates, managed via the **Pages** root folders


.. _docs_usage_front_back_matter_title:

The Title Page
==============

Add a document at the very top of each **Novel** root folder with the novel title. Use ``#!`` on
the level-1 heading to mark it as the title page (excluded from automatic TOC, styled specially).

:bdg-info:`Example` (default new project template)

.. code-block:: md

   Jane Doe[br]
   Address Line 1[br]
   Address Line 2 <<

   [vspace:5]

   #! My Novel

   >> **By Jane Doe** <<

   >> Word Count: [field:textWords] <<

- ``#!`` marks the level-1 heading as the **title page** (excluded from auto-TOC, special styling)
- Author/address above, centred by default
- Word count and other stats via :ref:`docs_usage_formatting_counts`


.. _docs_usage_front_back_matter_pages:

Additional Pages
================

Insert ``[new page]`` on its own line for a page break before following text (see
:ref:`docs_usage_formatting_breaks`).


.. _docs_usage_front_back_matter_unnumbered:

Unnumbered Chapters (Prologue, Epilogue, Interludes)
====================================================

Use ``##!`` on a level-2 heading to exclude from automatic chapter numbering. Useful for prologues,
epilogues, interludes.

:bdg-info:`Example`

.. code-block:: md

   ##! Prologue: The Ancient War

   Chapter Text


.. _docs_usage_front_back_matter_pagesystem:

Page Types System (Structured Front/Back Matter)
=================================================

For structured pages (copyright, dedication, table of contents, acknowledgments, etc.), UmbraEdit
provides a **Page Types** system. Pages are created from **page type definitions** with:

- **Fields** — Custom inputs (text, textarea, number, boolean, select) with optional metadata
  binding (e.g., ``from: book.copyrightYear``)
- **Templates** — Jinja2-like rendering with ``{{variable}}`` and ``{% if %}``
- **Variants** — Per-format overrides (print/EPUB/audiobook)
- **Build config** — ``newPageBefore``, ``headingStyle``, ``generated``, ``spoken``

Pages are created under **Front Matter** / **Back Matter** root folders via the project tree.

Default page types (Chicago order):

| Page Type | Matter | Order | Typical Fields |
|-----------|--------|-------|----------------|
| halfTitle | front | 10 | — |
| titlePage | front | 20 | (uses metadata) |
| copyrightPage | front | 30 | ``from: book.copyrightYear``, ``from: book.copyrightHolder`` |
| dedication | front | 40 | dedicationText (textarea) |
| epigraph | front | 50 | epigraphText, attribution |
| tableOfContents | front | 60 | — |
| foreword | front | 70 | forewordText |
| preface | front | 80 | prefaceText |
| acknowledgments | front | 90 | ackText |
| introduction | front | 100 | introText |
| prologue | front | 110 | — |
| afterword | back | 10 | afterwordText |
| epilogue | back | 20 | — |
| appendix | back | 30 | appendixText |
| glossary | back | 40 | generated |
| bibliography | back | 50 | bibText |
| index | back | 60 | generated |
| colophon | back | 70 | colophonText |
| aboutAuthor | back | 80 | bioText |
| alsoBy | back | 90 | booksList |
| ads | back | 100 | adText |
| teaser | back | 110 | teaserText |

Creating a Page
---------------

1. Right-click **Front Matter** or **Back Matter** root folder → **Add Page**.
2. Select a page type (e.g., ``copyrightPage``).
3. Fill in fields — some auto-populate from metadata (``from:``).
4. The page is created with a handle like ``page-copyrightPage``.

Page content is rendered at manuscript build time using the page type's template and the field
values. Templates support ``{{variable}}`` and basic ``{% if %}`` logic.

Variants
--------

Each page type can have **format-specific variants** (print, epub, audio). For example, a
``copyrightPage`` might include the ISBN in print but not in EPUB. Define variants in the page
type JSON (see :ref:`umbra_pages`).

Generated Pages
---------------

Some page types (``tableOfContents``, ``glossary``, ``index``) are **generated** — their content
is built automatically at manuscript build time. Mark with ``"generated": true`` in the page type
build config.

Spoken Pages (Audiobook)
------------------------

Pages with ``"spoken": true`` in their build config are included in the audiobook build as spoken
matter (front/back). The text is processed through the utterance derivation pipeline.


Next Steps
==========

- :ref:`docs_ui_manuscript` — Manuscript Build tool
- :ref:`umbra_pages` — Page type definitions (developer docs)
- :ref:`docs_usage_formatting_counts` — Word counts on title page