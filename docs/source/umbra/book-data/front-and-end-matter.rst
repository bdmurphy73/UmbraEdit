Front and End Matter
====================

.. _umbra_book_data_front_and_end_matter:

**Front matter** (pages before the story) and **back matter** (pages after the story) are
managed through UmbraEdit's **Page Types** system. Pages are created from **page type
definitions** with fields, templates, and format-specific variants.

Pages live under the **Front Matter** and **Back Matter** root folders in the project tree,
and their data is stored in ``umbra/pages.json``.


Page Types System
=================

A **page type** defines:

- **Fields** — Structured inputs (text, textarea, number, boolean, select) with optional
  metadata binding (``from: book.title``).
- **Template** — Jinja2-like rendering with ``{{variable}}`` and ``{% if %}``.
- **Variants** — Per-format overrides (print, EPUB, audiobook).
- **Build config** — ``newPageBefore``, ``headingStyle``, ``generated``, ``spoken``.

Pages are created under **Front Matter** / **Back Matter** root folders via the project tree
(right-click → **Add Page**).


Default Front Matter Pages (Chicago Order)
==========================================

.. list-table:: Default Front Matter Pages
   :header-rows: 1
   :widths: 30 10 60

   * - Page Type
     - Order
     - Description
   * - ``halfTitle``
     - 10
     - Minimal page with just the book title
   * - ``titlePage``
     - 30
     - Full title, subtitle, author, publisher
   * - ``copyrightPage``
     - 40
     - Copyright notice, ISBNs, edition, publisher
   * - ``dedication``
     - 50
     - Dedication text
   * - ``epigraph``
     - 60
     - Quote/poem with source
   * - ``tableOfContents``
     - 70
     - Auto-generated or manual TOC
   * - ``foreword``
     - 80
     - By someone other than author
   * - ``preface``
     - 80
     - Author's introductory remarks
   * - ``acknowledgments`` (front)
     - 85
     - Acknowledgments (can be front or back)
   * - ``introduction``
     - 120
     - Introduction to the book's subject


Default Back Matter Pages (Chicago Order)
=========================================

.. list-table:: Default Back Matter Pages
   :header-rows: 1
   :widths: 30 10 60

   * - Page Type
     - Order
     - Description
   * - ``epilogue``
     - 5
     - Continuation after main story
   * - ``afterword``
     - 10
     - Author's closing remarks
   * - ``appendix``
     - 15
     - Supplementary material
   * - ``glossary``
     - 35
     - Definitions (can be generated)
   * - ``bibliography``
     - 45
     - Cited works
   * - ``index``
     - 55
     - Index placeholder (generated)
   * - ``colophon``
     - 100
     - Production notes, fonts, paper
   * - ``aboutAuthor``
     - 20
     - Author bio and photo
   * - ``alsoBy``
     - 30
     - List of other works
   * - ``teaser``
     - 30
     - Next book excerpt


Creating a Page
===============

1. Right-click **Front Matter** or **Back Matter** root folder → **Add Page**.
2. Select a page type (e.g., ``copyrightPage``).
3. Fill in fields — some auto-populate from metadata (``from:``).
4. The page is created with a handle like ``page-copyrightPage``.

Page content is rendered at build time using the page type's template and field values.


Page Type Definition (JSON)
===========================

Page types are defined in ``umbraedit/umbra/pagetypes/`` as JSON files. Example:

.. code-block:: json

   {
     "id": "copyrightPage",
     "label": "Copyright Page",
     "matter": "front",
     "order": 40,
     "fields": [
       { "key": "title", "label": "Title", "type": "text", "from": "book.title" },
       { "key": "author", "label": "Author", "type": "text", "from": "book.author" },
       { "key": "copyrightYear", "label": "Copyright Year", "type": "number", "from": "book.copyrightYear" },
       { "key": "copyrightHolder", "label": "Copyright Holder", "type": "text", "from": "book.copyrightHolder" },
       { "key": "isbn", "label": "ISBN", "type": "text", "from": "formats.paperback.isbn" },
       { "key": "publisher", "label": "Publisher", "type": "text", "from": "formats.paperback.publisher" }
     ],
     "template": "Copyright © {{copyrightYear}} {{copyrightHolder}}\n\nISBN: {{isbn}}\nPublished by {{publisher}}",
     "build": {
       "newPageBefore": true,
       "headingStyle": "normal",
       "generated": false
     },
     "variants": {
       "epub": { "enabled": true, "fields": [], "template": "..." },
       "audiobook": { "enabled": false }
     }
   }


Field Types
===========

| Type | Description |
|------|-------------|
| ``text`` | Single-line text |
| ``textarea`` | Multi-line text |
| ``number`` | Numeric input |
| ``boolean`` | Checkbox |
| ``select`` | Dropdown (requires ``options``) |

Field Properties:
- ``key`` — Internal identifier
- ``label`` — Display label
- ``type`` — One of above
- ``from`` — Metadata path to auto-populate (e.g., ``book.title``)
- ``optional`` — If true, field not required
- ``help`` — Tooltip text


Template Syntax
===============

Templates use a simplified Jinja2-like syntax:

- ``{{variable}}`` — Variable substitution
- ``{% if condition %}...{% endif %}`` — Conditional
- ``{% for item in list %}...{% endfor %}`` — Loops (limited)

Variables available:
- All metadata variables (``book.*``, ``formats.FMT.*``, ``custom.*``)
- Page fields (``fieldName``)
- ``format`` object (``format.name``, ``format.isbn``, etc.)


Variants (Per-Format Overrides)
===============================

Each page type can have **format-specific variants**:

.. code-block:: json

   "variants": {
     "print": {
       "enabled": true,
       "fields": [{"key": "isbn", "from": "formats.paperback.isbn"}],
       "template": "ISBN: {{isbn}}"
     },
     "epub": {
       "enabled": true,
       "fields": [{"key": "isbn", "from": "formats.epub.isbn"}],
       "template": "ISBN: {{isbn}}"
     },
     "audiobook": {
       "enabled": false
     }
   }

At build time, the active format's variant is used. If no variant for the format, base
definition is used.


Build Configuration
===================

.. csv-table:: Build Config
   :header: "Key", "Type", "Default", "Description"
   :widths: 25 15 15 45

   ``newPageBefore``, boolean, true, Insert page break before this page
   ``headingStyle``, enum, normal, ``normal`` | ``hidden`` (exclude from TOC)
   ``generated``, boolean, false, Content generated at build (TOC, index, glossary)
   ``spoken``, boolean, false, Include in audiobook as spoken matter

Pages with ``generated: true`` have their content built at build time (e.g., TOC, glossary,
index). Their template receives additional context (e.g., list of chapters).


Creating a Page (Step by Step)
==============================

1. Right-click **Front Matter** root folder → **Add Page**.
2. Select **Page Type** from dropdown (e.g., ``copyrightPage``).
3. The page editor opens with fields pre-populated from metadata (via ``from:``).
4. Edit fields as needed — click **Refresh from Metadata** to re-sync.
5. Edit the **Content** area for free-form text (supports ``{{variable}}``).
6. Click **Save**. Page created under **Front Matter** with handle like ``page-copyrightPage``.

Pages appear in the project tree under **Front Matter** / **Back Matter** in order.


Editing a Page
==============

Select the page in the project tree → page editor opens on the right:

- **Fields** tab — Structured inputs (some auto-populated)
- **Content** tab — Free-form Markdown with ``{{variable}}``
- **Settings** tab — Build config, variants

Changes auto-save after 500 ms.


Deleting a Page
===============

Right-click page in project tree → **Delete**. Moves to **Trash** root folder (recoverable).


Generated Pages
===============

Some page types are **generated** (``"generated": true``):

| Page Type | Generated Content |
|-----------|-------------------|
| ``tableOfContents`` | Chapter/scene list with page numbers |
| ``glossary`` | Terms from guide documents (kind: glossary) |
| ``index`` | Placeholder — Pandoc generates actual index |
| ``bibliography`` | Citations from ``@cite`` refs (future) |

Generated pages have no editable content — their template receives special context at build
time (e.g., chapter list for TOC).


Spoken Pages (Audiobook)
========================

Pages with ``"spoken": true`` in build config are included in the **audiobook build** as
spoken front/back matter. The text is processed through the utterance derivation pipeline
(speaker: narrator, tone: narration tone).

Enable ``spoken`` in the page type's build config or variant:

.. code-block:: json

   "build": {
     "spoken": true
   }


Format-Specific Pages
=====================

Some pages only make sense for certain formats:

| Page Type | Formats |
|-----------|---------|
| ``closingCredits`` | Audiobook only |
| ``ebookLinks`` | EPUB only |
| ``ads`` | Print only |
| ``teaser`` | Print / EPUB |

Disable for irrelevant formats via variant ``enabled: false``.


Spoken Matter (Audiobook)
=========================

The audiobook build includes **spoken front/back matter** from pages with ``spoken: true``.
These are processed through the utterance derivation pipeline (speaker: narrator, tone:
narration tone) and appear in the audiobook manifest as ``matter`` entries.

Typical spoken pages:
- ``halfTitle`` (title only)
- ``titlePage`` (title + author)
- ``copyrightPage`` (brief)
- ``dedication``
- ``epigraph``
- ``foreword`` / ``preface``
- ``acknowledgments``
- ``afterword``
- ``aboutAuthor``
- ``closingCredits`` (audiobook only)


Manuscript Build Integration
============================

During manuscript build:

1. Pages collected from ``umbra/pages.json`` in order (front → novel → back).
2. For each page, active format's variant selected (or base).
3. Template rendered with:
   - All metadata variables
   - Page fields
   - Format object
   - For generated pages: special context (chapter list, etc.)
4. Rendered HTML/Markdown inserted into manuscript at correct position.
5. For audiobook: spoken pages also fed to utterance derivation.


Next Steps
==========

- :ref:`umbra-book-data-metadata` — Metadata variables for page templates
- :ref:`umbra_output_publishing` — How pages appear in publish package
- :ref:`umbra_output_print_pdf` — Print PDF page rendering
- :ref:`umbra_output_epub` — EPUB page rendering
- :ref:`umbra_output_audiobook_package` — Spoken pages in audiobook