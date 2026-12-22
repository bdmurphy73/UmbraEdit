Publishing
==========

.. _umbra_output_publishing:

The **Publish Package** is UmbraEdit's complete, verified deliverable for distributors,
printers, retailers, and audiobook platforms. It bundles your manuscript, metadata, assets,
covers, and quality assurance into a single, self-contained, verifiable package.

What Is a Publish Package?
==========================

A **Publish Package** is a directory containing everything needed to distribute your book:

.. code-block:: text

   publish/<retailer>/<edition_id>/
   ├── manuscript.md           # Full manuscript (Markdown)
   ├── metadata.json           # Complete book + format metadata
   ├── manifest.json           # File listing with SHA-256 hashes
   ├── checks.json             # Gate report (quality assurance)
   ├── covers/
   │   ├── paperback.jpg
   │   ├── hardback.pdf
   │   ├── epub.png
   │   └── audiobook.png
   ├── assets/                 # Referenced images (SHA-256 named)
   ├── epub/                   # If EPUB enabled
   │   └── book.epub
   ├── print/                  # If print PDF enabled
   │   └── book-print.pdf
   └── audio/                  # If audiobook enabled
       ├── manifest.json
       ├── chapters/
       ├── voices/
       └── ...

The package is:
- **Complete** — All content, metadata, assets, covers in one place
- **Verifiable** — ``manifest.json`` lists every file with SHA-256
- **Gate-validated** — All publish gates passed (no block failures)
- **Retailer-ready** — Optional retailer-specific validation (KDP, IngramSpark, etc.)


Building a Publish Package
==========================

**Via UI:**
1. **Tools → Publish Package**
2. Select **Retailer** (optional): ``kdp``, ``ingramspark``, ``draft2digital``, ``kobo``,
   ``apple``, ``generic``
3. Choose **Output Location**
4. Click **Build**

**Via CLI:**
.. code-block:: bash

   python -m umbraedit publish --retailer kdp --output ./publish

The build process:
1. Runs all **publish gates** (blocks if any fail)
2. Renders ``manuscript.md`` (full manuscript with front/back matter)
3. Collects all referenced assets from Asset Store
4. Builds EPUB (if enabled), Print PDF (if enabled), Audiobook package (if enabled)
5. Generates ``metadata.json``, ``manifest.json``, ``checks.json``
6. Verifies all files match manifest SHA-256
7. Validates ``manuscript.md`` with Pandoc


Prerequisites (Must Pass Before Build)
======================================

Run **Tools → Run Checks** first. All **block** gates must pass:

| Gate | Trigger |
|------|---------|
| ``coverMissing`` | Enabled format has no cover |
| ``coverInvalid`` | Cover wrong type/size/DPI/aspect |
| ``assetMissing`` | Referenced asset not in store |
| ``assetCorrupt`` | Asset SHA-256 mismatch |
| ``emptyDocumentIncluded`` | Document in tree has no content |
| ``reviewOpen`` | Open review annotations (if ``review.blockPublishOnOpen`` on) |

Fix all block issues before building.


Package Contents in Detail
==========================

``manuscript.md``
-----------------

The complete manuscript as a single Markdown file:

- Front matter pages (rendered from page templates)
- All novel documents in tree order (chapters, scenes)
- Back matter pages
- All ``{{variable}}`` resolved
- ``%Voice:`` lines included (for audiobook reference)
- ``[attr]`` spans included
- Character tokens (``{charN}``) resolved

``metadata.json``
-----------------

Complete book + format metadata for the target retailer/format:

.. code-block:: json

   {
     "v": 1,
     "book": { "title": "...", "author": "...", "isbn": "...", ... },
     "formats": {
       "paperback": { "enabled": true, "isbn": "...", "publisher": "...", ... },
       "epub": { "enabled": true, ... },
       "audiobook": { "enabled": true, "narrator": "...", ... }
     },
     "custom": { "dedicationName": "..." }
   }

``manifest.json``
-----------------

SHA-256 manifest for **verifiable integrity**:

.. code-block:: json

   {
     "v": 1,
     "editionId": "main",
     "retailer": "kdp",
     "createdAt": "2026-01-15T10:30:00Z",
     "files": [
       { "path": "manuscript.md", "sha256": "a1b2...", "category": "manuscript", "size": 123456 },
       { "path": "covers/paperback.jpg", "sha256": "c3d4...", "category": "cover", "size": 245760 },
       { "path": "assets/a1b2c3d4.png", "sha256": "e5f6...", "category": "asset", "size": 102400 }
     ]
   }

Verify with: ``sha256sum -c manifest.json``

``checks.json``
---------------

Full gate report:

.. code-block:: json

   {
     "v": 1,
     "passed": true,
     "gates": [
       { "id": "coverMissing", "scope": "publish", "severity": "block", "status": "pass" },
       { "id": "assetMissing", "scope": "publish", "severity": "block", "status": "pass" }
     ],
     "summary": { "passed": 12, "failed": 0, "advisory": 2 }
   }

``covers/``
-----------

Per-format cover files:

- ``paperback.jpg`` / ``.pdf`` — Print cover (wraparound for print)
- ``hardback.pdf`` — Hardback wraparound
- ``epub.png`` — EPUB cover (1:1.6, 2560×1600+)
- ``audiobook.png`` — Audiobook cover (square, 2400–3200px)

``assets/``
-----------

All images referenced via ``[image:assetId|Caption]`` in the manuscript, copied with
SHA-256 filenames. Listed in ``manifest.json``.

``epub/book.epub`` (if EPUB enabled)
------------------------------------

Validated EPUB 3.0 with:
- Proper metadata (DC, OPF)
- Navigation document (TOC)
- Embedded fonts (if specified)
- Images in ``OEBPS/images/``
- CSS from project settings

``print/book-print.pdf`` (if Print enabled)
-------------------------------------------

Print-ready PDF:
- 300 DPI, CMYK (if configured)
- Correct trim size, bleed, margins
- Embedded fonts (subsetted)
- Page numbers, running heads per style

``audio/`` (if Audiobook enabled)
---------------------------------

Complete audiobook package (see :doc:`audiobook-package`).


Retailer-Specific Validation
============================

Optional ``--retailer`` flag adds retailer-specific checks:

| Retailer | Additional Checks |
|----------|-------------------|
| ``kdp`` | EPUB validation (epubcheck), cover specs, metadata completeness |
| ``ingramspark`` | Print PDF (300 DPI, CMYK, bleed), EPUB, cover specs |
| ``draft2digital`` | EPUB validation, metadata mapping |
| ``kobo`` | EPUB validation, cover specs |
| ``apple`` | EPUB validation, sample, cover specs |

If retailer checks fail, the build fails with specific error messages.


Distributing the Package
========================

Upload the **entire package folder** to your retailer/distributor:

- **Amazon KDP**: Upload ``manuscript.md`` (or EPUB) + cover separately; or use package with
  their ingestion tool.
- **IngramSpark**: Upload ``print/book-print.pdf`` + ``epub/book.epub`` + covers; metadata
  from ``metadata.json``.
- **Draft2Digital**: Upload ``epub/book.epub`` + cover; metadata auto-filled.
- **Direct to printer**: Send ``print/`` folder (PDF + cover) + ``metadata.json``.
- **Audiobook platforms**: Upload ``audio/`` folder (Audible, Findaway, Authors Republic).

**Keep the package folder** — it's your verified, reproducible deliverable. Reprints or new
formats start from this package.


Updating After Publication
==========================

1. Make edits in UmbraEdit.
2. Increment version (or use ``custom.version``).
3. Re-run **Tools → Publish Package** (same retailer).
4. New package generated with updated content + same manifest structure.
5. Upload new files to retailer (most support "update manuscript/cover").

The SHA-256 manifest makes it easy to verify what changed between versions.


Next Steps
==========

- :doc:`print-pdf` — Print PDF generation details
- :doc:`epub` — EPUB generation details
- :doc:`audiobook-package` — Audiobook package structure
- :doc:`build-formats` — Build format configuration
- :doc:`../../tutorials/publish` — Step-by-step publish tutorial
- :doc:`../../umbra/book-data/covers` — Cover specifications
- :doc:`../../umbra/book-data/metadata` — Metadata fields