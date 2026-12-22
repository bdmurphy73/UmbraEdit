Core Concepts
=============

Understanding these core concepts will help you work effectively with UmbraEdit.

Project Structure
-----------------

An UmbraEdit project is a **folder** containing:

.. code-block:: text

    MyNovel/
    ├── content/              # Your manuscript documents (.md files)
    │   ├── chapter-01.md
    │   ├── chapter-02.md
    │   └── ...
    ├── umbra/                # Project metadata and sidecars (JSON)
    │   ├── metadata.json     # Book metadata (title, author, formats, etc.)
    │   ├── sheet.json        # Character/entity sheets
    │   ├── voices.json       # Voice matrix registry
    │   ├── tones.json        # Tone definitions
    │   ├── settings.json     # Project-specific settings
    │   ├── pages.json        # Page type instances (front/back matter)
    │   ├── edition.json      # Edition info (for translations)
    │   ├── series.json       # Series bible link
    │   ├── outbox.jsonl      # Sync outbox (operations to push)
    │   ├── acked.json        # Synced revision tracking
    │   ├── state.json        # Sync state (cursor, timestamps)
    │   ├── conflicts.json    # Unresolved sync conflicts
    │   ├── review.json       # Review flags per document/line
    │   ├── review-notes.json # Annotation data
    │   ├── pronunciations.json
    │   ├── ingest-runs.json  # DOCX import history
    │   ├── cache/            # Cached data
    │   │   ├── review.json
    │   │   └── ...
    │   └── assets/           # Content-addressed binary store
    │       ├── index.json
    │       └── ab/cd/ef...   # SHA-256 sharded files
    ├── UEProject.UEx         # Project tree (XML, compatible with novelWriter)
    └── .git/                 # Version control (recommended)

**Key point:** Everything is human-readable. You can open ``.md`` files in any text editor, inspect ``.json`` files, and use Git for version control.

Documents vs. Pages
-------------------

- **Documents** (``content/*.md``) — Your actual writing: chapters, scenes, notes. These are plain Markdown with UmbraEdit extensions (``%Voice:``, ``[attr]``, ``{charN}``, ``{{variable}}``).

- **Pages** (``umbra/pages.json``) — Structured front/back matter: title page, copyright, dedication, table of contents, etc. Defined by **page types** with fields, templates, and format-specific variants.

The Project Tree
----------------

The left sidebar shows a **tree** of your project items:

- **Novel** — Chapters and scenes (the manuscript body)
- **Notes** — Research, character sketches, outlines
- **Guide** — Translation analysis, style guides, glossaries
- **Pages** — Front/back matter page instances

You can drag and drop to reorder, create folders, and reorganise. The tree order determines the manuscript build order.

Matter: Front, Body, Back
-------------------------

UmbraEdit follows book publishing conventions:

| Matter | Purpose | Examples |
|--------|---------|----------|
| **Front** | Before the story starts | Half title, title page, copyright, dedication, epigraph, table of contents, foreword, preface, acknowledgments, introduction, prologue |
| **Body** | The story itself | Chapters and scenes |
| **Back** | After the story ends | Epilogue, afterword, appendices, glossary, bibliography, index, colophon, about the author, ads, teaser |

When you build the manuscript, UmbraEdit assembles documents in tree order, grouped by matter.

Metadata and Variables
----------------------

**Book metadata** (``umbra/metadata.json``) stores:

- **Book fields:** title, subtitle, author, pen name, series, language, copyright, description, keywords, BISAC, audience, content warnings
- **Formats:** paperback, hardback, epub, audiobook — each with its own ISBN, publisher, publication date, price, trim size, paper, cover
- **Custom variables:** Any key/value pairs you define

**Variables** (``{{variable}}``) are resolved at build time:

.. code-block:: markdown

   # {{book.title}}

   By {{book.author}}

   ISBN: {{formats.paperback.isbn}}

   Copyright © {{book.copyrightYear}} {{book.copyrightHolder}}

   {{custom.dedicationName}}

Variable paths use dot notation: ``book.title``, ``formats.paperback.isbn``, ``custom.myKey``.

Character Slots and Tokens
--------------------------

Characters are assigned **slot numbers** (1, 2, 3...). In your text, reference them with tokens:

.. code-block:: markdown

   {char1} walked into the room. {char1 fn} smiled.

   {char2 ln} frowned at {char1 nick}.

Token syntax: ``{charN}`` or ``{charN attr}`` where ``attr`` is ``fn`` (first name), ``mn`` (middle), ``ln`` (last), ``nick`` (nickname), ``title``, ``suffix``, or ``full_name`` (default).

Speaker Tags and Voice Lines
----------------------------

Dialogue paragraphs carry a ``%Voice:`` annotation line:

.. code-block:: markdown

   %Voice: spk=alice tone=calm

   "I'm not sure about this," Alice said.

``spk`` is the **speaker tag** (matches a character sheet tag). Other keys:

- ``tone`` — dialogue tone (e.g., ``calm``, ``angry:2``)
- ``ntone`` — narration tone for the paragraph
- ``lang`` — BCP 47 language code (e.g., ``en``, ``es``, ``zh-Hans``)
- ``scope=scene`` — marks a scene-level narration tone

Editions and Translations
-------------------------

An **edition** is a separate project linked to a source project, created for translation:

- Lives in a sibling folder: ``MyNovel-ed-zh-Hans/``
- Shares structure but has its own ``umbra/edition.json`` tracking:
  - Source project path and edition ID
  - Per-document status (untranslated / translated / stale)
  - Paragraph alignment (source index ↔ target index)
  - Pending metadata translations
  - Glossary (character name mappings)
  - Translation prompt template

The Translation Guide
---------------------

**Guide documents** (class ``Guide``) provide translation instructions:

- **Analysis** — Paragraph-by-paragraph intent, subtext, register, cultural notes
- **Style** — Tone, voice, formatting conventions
- **Glossary** — Term translations
- **Language** — Target-language specific guidance

Guide documents use keywords: ``@guide: analysis``, ``@chapter: chapter-01``, ``@status: approved``, ``@lang: zh``.

Sync and UmbraStore
-------------------

**UmbraStore** is a lightweight server for multi-device sync:

- Each device has a **device ID** and **actor ID**
- Changes go to an **outbox** (``umbra/outbox.jsonl``) as operations: ``doc.put``, ``doc.delete``, ``tree.put``, ``sidecar.put``
- **Push** sends outbox to server; **pull** fetches changes since last cursor
- **Three-way merge** for concurrent edits (base / ours / theirs)
- **Conflicts** stored in ``umbra/conflicts.json`` for manual resolution
- **Sidecars** (sheet.json, metadata.json, etc.) synced with set-union merge

Assets and Content-Addressed Storage
------------------------------------

Binary files (images, covers, voice matrices, audio samples) go into **Asset Store**:

- Stored by **SHA-256** hash: ``umbra/assets/ab/cdef1234.png``
- **Deduplicated** — same content = same file
- **Roles:** figure, cover, voiceMatrix, audioSample, other
- **Validation:** SVG sanitization, MIME type checking, dimension extraction
- **Referenced** in text as ``[image:assetId|caption]``

Gates: Quality Checks
----------------------

**Gates** are automated checks that run before build/publish/audio:

- **Advisory** — Warning only (e.g., ``unusedAsset``)
- **Block** — Prevents operation (e.g., ``coverMissing`` for enabled format)

Run gates manually: ``Tools → Run Checks`` or they run automatically before publish/audio.

Common gate rules:

| Rule | Severity | Description |
|------|----------|-------------|
| ``coverMissing`` | Block | Required cover not set for enabled format |
| ``coverInvalid`` | Block | Cover wrong type, size, aspect, or DPI |
| ``assetMissing`` | Block | Referenced asset file not found |
| ``assetCorrupt`` | Block | Asset SHA-256 mismatch |
| ``emptyDocumentIncluded`` | Advisory | Document in tree has no content |
| ``reviewOpen`` | Advisory | Unresolved review annotations (blocks publish if configured) |
| ``speakerUnassigned`` | Block | Dialogue without speaker (audio) |
| ``attribDropSameVoice`` | Block | Attribution dropped but same voice (audio) |

Next Steps
----------

- :doc:`installation` — Get UmbraEdit running
- :doc:`tour` — Interface walkthrough
- :doc:`../tutorials/first-book` — Write your first book