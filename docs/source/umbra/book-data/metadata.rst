.. _umbra-book-data-metadata:

Metadata
========

.. versionadded:: 2026.11

UmbraEdit stores book-level and format-specific metadata in the project's
``umbra/metadata.json`` sidecar file. This metadata is used by the publishing
gates, the manuscript build, and can be referenced in your documents using
template variables.

The metadata is organized into three categories:

- **Book metadata** — Title, author, series, copyright, description, keywords,
  BISAC codes, audience, content warnings, etc.
- **Format metadata** — Per-format settings for paperback, hardback, EPUB, and
  audiobook (ISBN, publisher, publication date, price, trim size, etc.)
- **Custom metadata** — Free-form key/value pairs you define yourself

All metadata is edited in the **Metadata** panel of the Project Tree (left
pane). The panel shows a tree with *Book*, each enabled format, and *Custom
Fields*. Select an entry to edit its fields in the form on the right.


.. _umbra-book-data-metadata-variables:

Metadata Variables
------------------

Template variables allow you to insert metadata values into your documents.
This is useful for front matter pages (copyright page, title page, dedication)
and anywhere you want to avoid duplicating information.

.. _umbra-book-data-metadata-variables-create:

Creating Variables
~~~~~~~~~~~~~~~~~~

Variables are not created directly — they correspond to the fields in the
Metadata panel. To make a value available as a variable:

1. Open the **Metadata** panel in the Project Tree (left pane).
2. Select **Book** or a specific format (Paperback, Hardback, EPUB, Audiobook).
3. Fill in the fields you need. For example, set *Title*, *Author*, *ISBN*,
   *Publisher*, *Publication Date*, etc.
4. For custom values, select **Custom Fields**, click **+ Add Custom Field**,
   and enter a key (e.g., ``dedicationName``) and value (e.g., ``Jane Doe``).

Once a field has a value, it becomes available as a template variable.


.. _umbra-book-data-metadata-variables-names:

Knowing Variable Names
~~~~~~~~~~~~~~~~~~~~~~

Every field has a canonical variable path. The path uses dot notation
starting with the category:

.. list-table:: Variable Path Prefixes
   :header-rows: 1
   :widths: 30 70

   * - Prefix
     - Description
   * - ``book.``
     - Book-level fields (title, author, series, copyright, etc.)
   * - ``formats.<format>.``
     - Format-specific fields (isbn, publisher, price, etc.)
   * - ``custom.``
     - Custom key/value pairs
   * - ``date``
     - Current date in ISO format (YYYY-MM-DD)

**Book fields** (prefix ``book.``):

.. list-table:: Book Metadata Variables
   :header-rows: 1
   :widths: 40 60

   * - Variable
     - Description
   * - ``book.title``
     - Book title
   * - ``book.subtitle``
     - Book subtitle
   * - ``book.author``
     - Author name
   * - ``book.penName``
     - Pen name
   * - ``book.series``
     - Series name
   * - ``book.seriesNumber``
     - Series number
   * - ``book.language``
     - Language code (e.g., ``en``)
   * - ``book.copyrightYear``
     - Copyright year
   * - ``book.copyrightHolder``
     - Copyright holder name
   * - ``book.description``
     - Book description/blurb
   * - ``book.keywords``
     - Comma-separated keywords
   * - ``book.bisac``
     - Comma-separated BISAC codes
   * - ``book.audience``
     - Target audience
   * - ``book.contentWarnings``
     - Comma-separated content warnings

**Format fields** (prefix ``formats.<format>.``, where ``<format>`` is
``paperback``, ``hardback``, ``epub``, or ``audiobook``):

.. list-table:: Format Metadata Variables
   :header-rows: 1
   :widths: 40 60

   * - Variable
     - Description
   * - ``formats.paperback.isbn``
     - Paperback ISBN
   * - ``formats.paperback.publisher``
     - Paperback publisher
   * - ``formats.paperback.publicationDate``
     - Paperback publication date
   * - ``formats.paperback.price``
     - Paperback price (JSON object, e.g., ``{"USD": 14.99}``)
   * - ``formats.paperback.trim``
     - Paperback trim size
   * - ``formats.paperback.pageCount``
     - Paperback page count
   * - ``formats.paperback.paper``
     - Paperback paper type
   * - ``formats.hardback.isbn``
     - Hardback ISBN
   * - ``formats.hardback.binding``
     - Hardback binding type
   * - ``formats.epub.isbn``
     - EPUB ISBN
   * - ``formats.audiobook.isbn``
     - Audiobook ISBN
   * - ``formats.audiobook.narrator``
     - Audiobook narrator
   * - ``formats.audiobook.durationSeconds``
     - Audiobook duration in seconds

**Custom fields** (prefix ``custom.``):

Any key you add under **Custom Fields** becomes available as
``custom.<yourKey>``. For example, if you add a custom field with key
``dedicationName`` and value ``Jane Doe``, the variable is
``custom.dedicationName``.


.. _umbra-book-data-metadata-variables-usage:

Using Variables in Documents
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To insert a metadata value into a document, use the double-curly-brace
syntax:

.. code-block:: text

   {{book.title}}
   {{book.author}}
   {{formats.paperback.isbn}}
   {{custom.dedicationName}}

The variable is resolved during the manuscript build (or when the document
is previewed in the build output). The resolved value replaces the
``{{...}}`` placeholder.

.. admonition:: Where Variables Work
   :class: note

   Variables are resolved in:
   
   - Front matter and back matter page content (edited in the Metadata panel)
   - Front/back matter page *fields* (e.g., the ``author`` field of a
     foreword page)
   - Manuscript build output (the generated document)
   
   Variables are **not** resolved in:
   
   - Novel content (chapters, scenes) — those use a different syntax for
     cross-references
   - Project notes
   - The editor preview pane (only the build output shows resolved values)

.. _umbra-book-data-metadata-variables-examples:

Examples
~~~~~~~~

**Copyright Page**

In the Metadata panel, the *Copyright Page* page type has fields that are
pre-filled from metadata. You can also edit the page content directly:

.. code-block:: markdown

   # {{book.title}}

   {{book.subtitle}}

   By {{book.author}}

   Copyright © {{book.copyrightYear}} {{book.copyrightHolder}}

   All rights reserved.

   ISBN-13 (Paperback): {{formats.paperback.isbn}}
   ISBN-13 (EPUB): {{formats.epub.isbn}}

   Published by {{formats.paperback.publisher}}

   First edition: {{formats.paperback.publicationDate}}


**Dedication Page**

.. code-block:: markdown

   For {{custom.dedicationName}}, who taught me to love stories.


**Title Page**

The *Title Page* page type uses the ``title`` and ``subtitle`` fields from
metadata automatically, but you can also reference them in the page content:

.. code-block:: markdown

   # {{book.title}}

   {{book.subtitle}}

   A novel by {{book.author}}


**Series Page**

.. code-block:: markdown

   # {{book.series}}

   Book {{book.seriesNumber}} in the series.

   Previous books:

   {{custom.previousBooks}}


.. _umbra-book-data-metadata-variables-format:

Format-Specific Builds
~~~~~~~~~~~~~~~~~~~~~~

When you build a specific format (Paperback, Hardback, EPUB, Audiobook), the
variable resolver uses that format's metadata. For example, if you build the
**Paperback** format:

- ``{{formats.paperback.isbn}}`` resolves to the paperback ISBN
- ``{{formats.epub.isbn}}`` resolves to the EPUB ISBN (if set)
- ``{{formats.audiobook.isbn}}`` resolves to the audiobook ISBN (if set)

This allows you to create a single copyright page template that shows the
correct ISBN for each format.

.. admonition:: Format Must Be Enabled
   :class: caution

   A format's metadata is only used if the format is **enabled** in the
   Metadata panel (check the *Enabled for Publishing* box for that format).
   Disabled formats are skipped by the build and their variables may resolve
   to empty strings.


.. _umbra-book-data-metadata-variables-troubleshooting:

Troubleshooting
~~~~~~~~~~~~~~~

**Variable shows as ``{{book.title}}`` in output**

The variable was not resolved. Check:

1. The field has a value in the Metadata panel.
2. You are viewing the *build output*, not the editor preview.
3. For format-specific variables, the format is enabled in the Metadata panel.

**Variable resolves to empty string**

The field exists but is empty. Fill in the field in the Metadata panel.

**``custom.<key>`` not working**

Custom field keys must be valid identifiers (letters, numbers, underscore,
no spaces). The key is case-sensitive.

**ISBN format**

Enter ISBNs with or without hyphens (e.g., ``978-1-234567-89-0`` or
``9781234567890``). The build will validate the check digit.

**Price format**

Prices are stored as JSON objects. Example:

.. code-block:: json

   {"USD": 14.99, "EUR": 13.99, "GBP": 11.99}

In templates, the price object is inserted as JSON. For a specific currency,
you would need to handle it in your template logic (not currently supported
directly in simple variable substitution).


.. _umbra-book-data-metadata-panel:

The Metadata Panel
------------------

The Metadata panel in the Project Tree (left pane) has a tree view with three
top-level groups:

.. _umbra-book-data-metadata-panel-front:

Front Matter
~~~~~~~~~~~~

Lists all front matter pages in Chicago Manual of Style order. Each page
shows its type and order. You can:

- **Add pages** — Click the **+** button to add standard front matter pages
  (Half Title, Title Page, Copyright Page, Dedication, Epigraph, Table of
  Contents, Foreword, etc.)
- **Edit pages** — Select a page to edit its fields and content in the form
  on the right.
- **Remove pages** — Select a page and click **–** to remove it.

Pages are stored in ``umbra/pages.json`` and rendered during the build.


.. _umbra-book-data-metadata-panel-front-default:

Default Front Matter Pages
..........................

Every new project automatically includes the following front matter pages,
in Chicago Manual of Style order:

.. list-table:: Default Front Matter Pages
   :header-rows: 1
   :widths: 30 20 50

   * - Page Type
     - Order
     - Description
   * - Half Title (Bastard Title)
     - 10
     - Minimal page with just the book title
   * - Title Page
     - 30
     - Full title, subtitle, author, publisher
   * - Copyright Page
     - 40
     - Copyright notice, ISBN, edition, publisher info
   * - Dedication
     - 50
     - Optional dedication text
   * - Epigraph
     - 60
     - Quote or poem with source attribution
   * - Table of Contents
     - 70
     - Auto-generated or manual TOC
   * - List of Illustrations/Tables
     - 65
     - Optional list of figures and tables
   * - Foreword
     - 80
     - Written by someone other than the author
   * - Preface
     - 80
     - Author's introductory remarks
   * - Acknowledgments (Front)
     - 85
     - Acknowledgments (can be in front or back)
   * - Introduction
     - 120
     - Introduction to the book's subject

Each page type has predefined **fields** (e.g., ``title``, ``author``,
``source`` for Epigraph) and a **content** area for free-form text. Fields
can be pre-filled from metadata using the ``from`` attribute (e.g.,
``from: book.title``).

.. _umbra-book-data-metadata-panel-front-variables:

Using Variables in Front Matter Pages
......................................

Front matter pages support metadata variables in both **fields** and
**content**. This allows you to create dynamic pages that automatically
update when metadata changes.

**Field Variables**

Fields with a ``from`` attribute are automatically populated from metadata
when the page is created or when you click **Refresh from Metadata**:

.. list-table:: Common Front Matter Field Variables
   :header-rows: 1
   :widths: 30 30 40

   * - Field
     - Variable Path
     - Source
   * - Title Page ``title``
     - ``book.title``
     - Book title
   * - Title Page ``subtitle``
     - ``book.subtitle``
     - Book subtitle
   * - Title Page ``author``
     - ``book.author``
     - Author name
   * - Copyright Page ``title``
     - ``book.title``
     - Book title
   * - Copyright Page ``author``
     - ``book.author``
     - Author name
   * - Copyright Page ``copyrightYear``
     - ``book.copyrightYear``
     - Copyright year
   * - Copyright Page ``copyrightHolder``
     - ``book.copyrightHolder``
     - Copyright holder
   * - Copyright Page ``isbn``
     - ``formats.<format>.isbn``
     - Format-specific ISBN
   * - Copyright Page ``publisher``
     - ``formats.<format>.publisher``
     - Format-specific publisher
   * - Title Page ``seriesName``
     - ``book.series``
     - Series name
   * - Title Page ``seriesNumber``
     - ``book.seriesNumber``
     - Series number

**Content Variables**

In the page content area, use ``{{...}}`` syntax to insert any metadata
variable:

.. code-block:: markdown

   # {{book.title}}

   {{book.subtitle}}

   By {{book.author}}

   Copyright © {{book.copyrightYear}} {{book.copyrightHolder}}

   ISBN-13 (Paperback): {{formats.paperback.isbn}}
   ISBN-13 (EPUB): {{formats.epub.isbn}}

   Published by {{formats.paperback.publisher}}

   First edition: {{formats.paperback.publicationDate}}

**Dedication Page Example**

.. code-block:: markdown

   For {{custom.dedicationName}}, who taught me to love stories.

**Series Page Example**

.. code-block:: markdown

   # {{book.series}}

   Book {{book.seriesNumber}} in the series.

   Previous books:

   {{custom.previousBooks}}

**Format-Specific Variables**

When building a specific format (Paperback, Hardback, EPUB, Audiobook),
the variable resolver uses that format's metadata:

- ``{{formats.paperback.isbn}}`` → Paperback ISBN
- ``{{formats.epub.isbn}}`` → EPUB ISBN
- ``{{formats.audiobook.narrator}}`` → Audiobook narrator

This allows a single copyright page template to show the correct ISBN
for each format.

.. admonition:: Refresh from Metadata
   :class: tip

   After editing metadata, select a front matter page and click
   **Refresh from Metadata** in the page editor to update fields with
   ``from`` attributes.


.. _umbra-book-data-metadata-panel-back:

Back Matter
~~~~~~~~~~~

Lists all back matter pages in Chicago order (Epilogue, Afterword, Appendix,
Endnotes, Glossary, Bibliography, Index Placeholder, Colophon, About the
Author, Also by this Author, etc.). Same add/edit/remove controls as Front
Matter.


.. _umbra-book-data-metadata-panel-back-default:

Default Back Matter Pages
.........................

Every new project automatically includes the following back matter pages:

.. list-table:: Default Back Matter Pages
   :header-rows: 1
   :widths: 30 20 50

   * - Page Type
     - Order
     - Description
   * - Epilogue
     - 5
     - Continuation after the main story
   * - Afterword / Author's Note
     - 10
     - Author's closing remarks
   * - Request for Review
     - 15
     - Call to action for reviews
   * - Appendix / Appendices
     - 15
     - Supplementary material
   * - Endnotes / Notes
     - 25
     - Chapter notes or references
   * - Glossary
     - 35
     - Definitions of terms
   * - Bibliography / References
     - 45
     - Cited works
   * - Index Placeholder
     - 55
     - Auto-generated index marker
   * - Colophon
     - 100
     - Production notes, fonts, paper
   * - About the Author
     - 20
     - Author bio and photo
   * - Also by this Author
     - 30
     - List of other works

.. _umbra-book-data-metadata-panel-back-variables:

Using Variables in Back Matter Pages
....................................

Back matter pages support the same variable syntax as front matter pages.
Common use cases:

**About the Author Page**

.. code-block:: markdown

   # {{book.author}}

   {{custom.authorBio}}

   Other books by {{book.author}}:

   {{custom.previousBooks}}

**Colophon Page**

.. code-block:: markdown

   This book was set in {{custom.fontFamily}}.

   Printed on {{formats.paperback.paper}} paper.

   ISBN: {{formats.paperback.isbn}}

**Also by This Author Page**

.. code-block:: markdown

   Other books by {{book.author}}:

   {{custom.previousBooks}}


.. _umbra-book-data-metadata-panel-back-format:

Format-Specific Back Matter
...........................

Audiobook and Ebook formats have their own back matter notes:

- **Audiobook**: Closing credits (title, author, narrator, producer, etc.)
- **Ebook**: Links to reviews, newsletter, next book, social media, author website

These are included as reference pages in new projects.


.. _umbra-book-data-metadata-variables-front:

Using Variables in Front Matter Pages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

This section provides a comprehensive guide to using metadata variables
specifically in front matter pages.

**Variable Syntax**

Use double curly braces with the variable path:

.. code-block:: text

   {{book.title}}
   {{book.author}}
   {{formats.paperback.isbn}}
   {{custom.dedicationName}}

**Field Pre-population**

When you create a front matter page, fields with a ``from`` attribute
are automatically populated from the corresponding metadata. For example,
the *Copyright Page* has a field ``isbn`` with ``from: formats.paperback.isbn``.
When you create the page, this field is automatically filled with the
paperback ISBN from metadata.

**Manual Variable Insertion**

In the page content area, you can manually insert any variable using
the ``{{...}}`` syntax. The variable is resolved during the manuscript
build.

**Example: Complete Copyright Page Template**

.. code-block:: markdown

   # {{book.title}}

   {{book.subtitle}}

   By {{book.author}}

   Copyright © {{book.copyrightYear}} {{book.copyrightHolder}}

   All rights reserved.

   ISBN-13 (Paperback): {{formats.paperback.isbn}}
   ISBN-13 (Hardback): {{formats.hardback.isbn}}
   ISBN-13 (EPUB): {{formats.epub.isbn}}
   ISBN-13 (Audiobook): {{formats.audiobook.isbn}}

   Published by {{formats.paperback.publisher}}
   {{formats.paperback.publicationDate}}

   {{formats.paperback.price.USD | default: "—"}} USD

   First edition: {{formats.paperback.publicationDate}}

   Cover design by {{custom.coverDesigner}}
   Interior design by {{custom.interiorDesigner}}

   Printed in {{formats.paperback.country | default: "the United States of America"}}

**Example: Dedication Page**

.. code-block:: markdown

   # Dedication

   For {{custom.dedicationName}},

   {{custom.dedicationText}}

**Example: Title Page**

.. code-block:: markdown

   # {{book.title}}

   {{book.subtitle}}

   A novel by {{book.author}}

   {{formats.paperback.publisher}}

**Example: Epigraph Page**

.. code-block:: markdown

   # Epigraph

   > "{{epigraph.text}}"
   >
   > — {{epigraph.source}}

**Example: Foreword Page**

.. code-block:: markdown

   # Foreword

   By {{foreword.author}}

   {{foreword.text}}

**Example: Series Page**

.. code-block:: markdown

   # {{book.series}}

   Book {{book.seriesNumber}} in the series.

   Previous books:

   {{custom.previousBooks}}

**Using Custom Fields**

Define custom fields in the **Custom Fields** section of the Metadata
panel, then reference them with ``custom.<key>``:

.. code-block:: markdown

   {{custom.dedicationName}}
   {{custom.authorBio}}
   {{custom.previousBooks}}
   {{custom.coverDesigner}}
   {{custom.editorName}}


.. _umbra-book-data-metadata-panel-metadata:

Metadata
~~~~~~~~

Contains the book and format metadata:

- **Book** — All book-level fields (title, author, series, copyright, etc.)
- **Paperback / Hardback / EPUB / Audiobook** — Format-specific fields.
  Each format has an *Enabled for Publishing* checkbox.
- **Custom Fields** — Free-form key/value pairs. Click **+** to add a new
  custom field.

Changes are saved automatically after a short delay (500 ms).


.. _umbra-book-data-metadata-panel-back:

Back Matter
~~~~~~~~~~~

Lists all back matter pages in Chicago order (Epilogue, Afterword, Appendix,
Endnotes, Glossary, Bibliography, Index Placeholder, Colophon, About the
Author, Also by this Author, etc.). Same add/edit/remove controls as Front
Matter.


.. _umbra-book-data-metadata-build-integration:

Build Integration
-----------------

The manuscript build uses metadata in several ways:

1. **Publishing Gates** — The build checks that required metadata is present
   for enabled formats (e.g., ISBN for Paperback/EPUB, narrator for
   Audiobook). Missing required fields block the build.

2. **Page Rendering** — Front/back matter pages are rendered using their
   templates with metadata variables resolved.

3. **Cover Generation** — The cover page uses format-specific metadata
   (ISBN, publisher, publication date).

4. **EPUB/PDF Metadata** — The generated EPUB and PDF files include metadata
   from the book and format fields (title, author, publisher, ISBN, etc.).

5. **Variable Resolution** — During the build, the tokenizer pre-processes
   documents and resolves ``{{...}}`` variables using the metadata for the
   target format.


.. _umbra-book-data-metadata-json:

JSON Structure
--------------

The metadata is stored in ``umbra/metadata.json`` with this structure:

.. code-block:: json

   {
     "v": 1,
     "book": {
       "title": "My Novel",
       "subtitle": "A Tale of Adventure",
       "author": "Jane Doe",
       "penName": "",
       "series": "The Chronicles",
       "seriesNumber": 1,
       "language": "en",
       "copyrightYear": 2026,
       "copyrightHolder": "Jane Doe",
       "description": "An epic adventure...",
       "keywords": ["fantasy", "adventure", "magic"],
       "bisac": ["FIC009000", "FIC010000"],
       "audience": "Young Adult",
       "contentWarnings": ["violence"]
     },
     "formats": {
       "paperback": {
         "enabled": true,
         "isbn": "9781234567890",
         "publisher": "Doe Press",
         "publicationDate": "2026-06-15",
         "price": {"USD": 14.99},
         "trim": "5.5x8.5",
         "pageCount": 320,
         "paper": "cream60"
       },
       "hardback": {
         "enabled": false,
         "isbn": "",
         "publisher": "",
         "publicationDate": "",
         "price": {},
         "trim": "5.5x8.5",
         "pageCount": null,
         "binding": "case"
       },
       "epub": {
         "enabled": true,
         "isbn": "9781234567891",
         "publisher": "Doe Press",
         "publicationDate": "2026-06-15",
         "price": {"USD": 9.99}
       },
       "audiobook": {
         "enabled": false,
         "isbn": "",
         "publisher": "",
         "publicationDate": "",
         "price": {},
         "narrator": "",
         "durationSeconds": null
       }
     },
     "custom": {
       "dedicationName": "Jane Doe",
       "previousBooks": "Book 1: The Beginning\nBook 2: The Middle"
     }
   }

Pages are stored in ``umbra/pages.json``:

.. code-block:: json

   {
     "pages": {
       "page-titlePage": {
         "handle": "page-titlePage",
         "pageType": "titlePage",
         "matter": "front",
         "order": 30,
         "fields": {
           "title": "My Novel",
           "subtitle": "A Tale of Adventure",
           "author": "Jane Doe"
         },
         "content": ""
       }
     }
   }

.. seealso::

   :ref:`umbra-book-data-front-and-end-matter` — Front and back matter pages
   :ref:`umbra-book-data-covers` — Cover specifications
   :ref:`umbra-output-publishing` — Publishing and build formats
   :ref:`umbra-reference-annotation-syntax` — Annotation syntax reference