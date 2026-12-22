Publish
=======

.. _umbra_tutorials_publish:

This tutorial walks you through building a **Publish Package** — a complete, validated
deliverable for distributors, printers, and retailers — from your UmbraEdit project.

Prerequisites
=============

- Completed manuscript (all chapters, front/back matter)
- Metadata complete for all enabled formats
- Covers added for all enabled formats
- :doc:`first-book` tutorial completed


What Is a Publish Package?
==========================

A **Publish Package** is a self-contained directory containing everything needed to
distribute your book:

.. code-block:: text

   package/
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
   │   ├── a1b2c3d4.png
   │   └── ...
   ├── epub/                   # If EPUB built
   │   └── book.epub
   ├── print/                  # If print PDF built
   │   └── book-print.pdf
   └── audio/                  # If audiobook built
       ├── manifest.json
       ├── chapters/
       ├── voices/
       └── ...

The package is **verifiable** (SHA-256 manifest), **complete** (all assets), and
**gate-validated** (quality checks passed).


Step 1: Complete Your Metadata
==============================

Before publishing, ensure all enabled formats have complete metadata:

1. **Metadata** panel → **Book** tab:
   - Title, subtitle, author, pen name
   - Series, series number
   - Language, copyright year/holder
   - Description, keywords, BISAC codes
   - Audience, content warnings
2. **Format tabs** (Paperback, Hardback, EPUB, Audiobook):
   - **Enabled** ✓
   - ISBN (validated)
   - Publisher, publication date
   - Price (JSON: ``{"USD": 14.99}``)
   - **Cover** added (required!)
   - Format-specific: trim/paper/pageCount (print), narrator/duration (audiobook)
3. Custom fields as needed.

Run **Tools → Run Checks** → Fix any **Block** gates before proceeding.


Step 2: Add Covers for All Formats
==================================

Each enabled format **requires** a cover:

| Format | Requirements |
|--------|--------------|
| **EPUB** | JPEG/PNG, 1:1.6 aspect, min 2560×1600px, max 10MB |
| **Audiobook** | JPEG/PNG, **square**, 2400–3200px, max 10MB |
| **Paperback** | PDF (preferred) or JPEG/PNG, 300 DPI, wraparound |
| **Hardback** | PDF (preferred) or JPEG/PNG, 300 DPI, wraparound |

Add in **Metadata → Format tab → Cover** field or **Tools → Asset Manager** (role: Cover).

Run **Tools → Run Checks** → ``coverMissing`` and ``coverInvalid`` gates must pass.


Step 3: Prepare Front/Back Matter
=================================

Ensure all front/back matter pages are created and ordered correctly:

- **Front Matter** (Chicago order): Half Title, Title Page, Copyright, Dedication, Epigraph,
  TOC, Foreword, Preface, Acknowledgments, Introduction, Prologue
- **Back Matter**: Epilogue, Afterword, Appendix, Glossary, Bibliography, Index, Colophon,
  About Author, Also By, Ads/Teaser

Pages created via **Front Matter** / **Back Matter** root folders → **Add Page**.

Check page content uses metadata variables (``{{book.title}}``, ``{{formats.paperback.isbn}}``,
``{{custom.dedicationName}}``) so they're correct per format.


Step 3: Run Quality Checks (Gates)
==================================

**Tools → Run Checks** runs the full gate engine:

**Publish Gates (blocking):**
- ``coverMissing`` — Required cover missing
- ``coverInvalid`` — Cover wrong type/size/DPI/aspect
- ``assetMissing`` — Referenced image/asset not in store
- ``assetCorrupt`` — Asset SHA-256 mismatch
- ``emptyDocumentIncluded`` — Document in tree has no content
- ``reviewOpen`` — Open review annotations (if ``review.blockPublishOnOpen`` enabled)

**Advisory gates:**
- ``unusedAsset`` — Asset in store but not referenced
- ``tokenUnresolved`` — Character token unresolved
- ``unusedTag`` — Tag defined but never referenced

Fix all **Block** issues. Advisory issues are warnings — fix if possible.


Step 4: Build the Publish Package
=================================

1. **Tools → Publish Package** (or ``python -m umbraedit publish <retailer_id>``).
2. Select **Retailer** (optional — for retailer-specific validation):
   - ``kdp`` (Amazon KDP)
   - ``ingramspark`` (IngramSpark)
   - ``draft2digital`` (Draft2Digital)
   - ``kobo`` (Kobo Writing Life)
   - ``apple`` (Apple Books)
   - ``generic`` (no retailer-specific checks)
3. Choose **Output Location** (default: ``<project>/publish/<retailer>/``).
4. Click **Build**.

The build process:
1. Runs all publish gates (blocks if any fail).
2. Renders manuscript.md (full manuscript with front/back matter).
3. Collects all referenced assets from Asset Store.
4. Builds EPUB (if enabled), Print PDF (if enabled), Audiobook package (if enabled).
5. Generates ``metadata.json``, ``manifest.json`` (SHA-256), ``checks.json`` (gate report).
6. Verifies all files match manifest SHA-256.
7. Validates manuscript.md with Pandoc.

Output location: ``<project>/publish/<retailer>/<edition_id>/``


Step 4: Verify the Package
==========================

After build, verify:

1. **Open ``manuscript.md``** — Check content, formatting, front/back matter.
2. **Open ``checks.json``** — All gates passed (no block failures).
3. **Open ``manifest.json``** — All files listed with SHA-256.
4. **Run ``sha256sum -c manifest.json``** — Verify file integrity.
5. **Open EPUB/PDF** — Visual check (calibre, Adobe Digital Editions, browser).
6. **Run retailer validator** (if provided) — e.g., Kindle Previewer for KDP.


Step 5: Distribute
==================

Upload the **entire package folder** to your retailer/distributor:

- **Amazon KDP**: Upload ``manuscript.md`` (or EPUB) + cover separately; or use the
  package folder with their ingestion tool.
- **IngramSpark**: Upload PDF (print) + EPUB + cover; metadata from ``metadata.json``.
- **Draft2Digital**: Upload EPUB + cover; metadata auto-filled from package.
- **Direct to printer**: Send ``print/`` folder (PDF + cover) + ``metadata.json``.
- **Audiobook platforms**: Upload ``audio/`` folder (Audible, Findaway, Authors Republic).

**Keep the package folder** — it's your verified, reproducible deliverable. Any future
reprints or format additions start from this package.


Retailer-Specific Notes
=======================

| Retailer | Key Requirements |
|----------|------------------|
| **KDP** | EPUB or DOCX, cover separate, ISBN optional (free ASIN) |
| **IngramSpark** | Print-ready PDF (300 DPI, CMYK), EPUB, separate cover |
| **Draft2Digital** | EPUB, auto-distributes to Apple, B&N, Kobo, etc. |
| **Kobo** | EPUB, cover, metadata |
| **Apple Books** | EPUB, cover, metadata, sample |
| **Audible/ACX** | Audiobook package (``audio/`` folder) |

The package's ``metadata.json`` contains all fields needed for retailer forms.


Updating After Publication
==========================

If you need to update after publishing:

1. Make edits in UmbraEdit.
2. Increment version in metadata (or use ``custom.version``).
3. Re-run **Tools → Publish Package** (same retailer).
4. New package generated with updated content + same manifest structure.
5. Upload new files to retailer (most support "update manuscript/cover").

The package's SHA-256 manifest makes it easy to verify what changed.


Troubleshooting
===============

| Issue | Solution |
|-------|----------|
| "Gate blocked: coverMissing" | Add cover in Metadata → Format → Cover |
| "Gate blocked: coverInvalid" | Check format requirements (aspect, DPI, size) |
| "Gate blocked: assetMissing" | Asset Manager → find missing → re-add |
| "Pandoc validation failed" | Check manuscript.md for invalid Markdown |
| "ISBN invalid" | Enter with/without hyphens; check digit validated |
| "Price format error" | Use JSON: ``{"USD": 14.99, "EUR": 13.99}`` |
| "Retailer rejected EPUB" | Check EPUB validation (calibre, epubcheck) |


Next Steps
==========

- :doc:`../../output/publishing` — Publish package structure
- :doc:`../../output/print-pdf` — Print PDF generation
- :doc:`../../output/epub` — EPUB generation
- :doc:`../../output/audiobook-package` — Audiobook package
- :doc:`../../umbra/book-data/covers` — Cover specifications
- :doc:`../../umbra/book-data/metadata` — Metadata fields