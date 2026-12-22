EPUB
====

.. _umbra_output_epub:

The **EPUB** build generates an EPUB 3.0 ebook from your manuscript. It produces a
validated, accessible EPUB with proper metadata, navigation, embedded fonts, and images.

Prerequisites
=============

- **EPUB** format enabled in Metadata
- Valid **EPUB cover** (JPEG/PNG, 1:1.6 aspect, min 2560×1600px)
- **Pandoc** installed (for Markdown → EPUB conversion)
- **epubcheck** (optional, for validation — run via **Tools → Run Checks**)


Build Pipeline
==============

1. **Manuscript → Markdown** — Full manuscript rendered
2. **Markdown → EPUB** — Pandoc converts to EPUB 3.0
3. **Post-processing** — UmbraEdit injects:
   - Custom metadata (from ``metadata.json``)
   - Navigation document (``nav.xhtml``)
   - Embedded fonts (subsetted)
   - Cover image (in ``OEBPS/images/``)
   - CSS (from project settings + template)
4. **Validation** — ``epubcheck`` (if available)
5. **Output** → ``epub/book.epub`` (in publish package) or ``build/epub/``


Configuration
=============

**Settings → Build → EPUB:**

| Setting | Description |
|---------|-------------|
| **Template** | Custom EPUB template path (override default) |
| **CSS** | Custom CSS path (override default) |
| **Font Family** | Base font for body text |
| **Heading Font** | Font for headings |
| **Font Size** | Base size (e.g., 1em) |
| **Line Height** | Leading multiplier |
| **Margins** | Page margins (CSS) |
| **Embed Fonts** | Embed fonts as subset (default: on) |
| **Font Subsetting** | Subset to used glyphs (default: on) |
| **TOC Depth** | Heading levels in nav (1–4) |
| **Cover Image** | Use format cover (default: on) |
| **Page Breaks** | Before chapters/scenes (CSS) |
| **Hyphenation** | CSS hyphens (language-aware) |
| **Language** | From ``book.language`` (BCP 47) |

**Format Metadata (used by EPUB):**

| Field | EPUB Metadata |
|-------|---------------|
| ``book.title`` | ``dc:title`` |
| ``book.author`` | ``dc:creator`` |
| ``book.language`` | ``dc:language`` |
| ``book.isbn`` | ``dc:identifier`` (ISBN-13) |
| ``book.publisher`` | ``dc:publisher`` |
| ``book.publicationDate`` | ``dc:date`` |
| ``book.description`` | ``dc:description`` |
| ``book.rights`` | ``dc:rights`` |
| ``formats.epub.isbn`` | ``dc:identifier`` (EPUB-specific) |
| ``formats.epub.publisher`` | ``dc:publisher`` (EPUB-specific) |
| ``formats.epub.publicationDate`` | ``dc:date`` (EPUB-specific) |
| ``formats.epub.price`` | Not in EPUB metadata (retailer-specific) |


Default Template & CSS
======================

**Default template** (``umbraedit/umbra/templates/epub.html``):

- Semantic HTML5 structure
- ``<nav epub:type="toc">`` for navigation document
- Semantic elements: ``<chapter>``, ``<section>``, ``<aside>`` for front/back matter
- ARIA roles for accessibility
- Responsive images (``max-width: 100%``)

**Default CSS** (``umbraedit/umbra/templates/epub.css``):

- Base typography (Georgia/Serif for body, Sans for headings)
- Chapter openings: drop cap, no indent first paragraph
- Scene breaks: ``* * *`` centered
- Front/back matter styling
- Responsive images (``max-width: 100%``)
- Footnotes as endnotes (EPUB 3 pop-up footnotes)
- Media queries for print/ebook readers


Cover Image
===========

- **Required** for EPUB format
- **Format:** JPEG or PNG
- **Aspect ratio:** 1:1.6 (±2%) — e.g., 1600×2560, 1800×2880
- **Minimum:** 2560×1600 pixels (long side × short side)
- **Maximum file size:** 10 MB
- **Placement:** ``OEBPS/images/cover.{ext}``, referenced in ``<meta property="og:image">`` and
  ``<itemref idref="cover" linear="no">`` in spine

Added via **Metadata → EPUB → Cover** or Asset Manager (role: ``cover``).


Navigation Document
===================

EPUB 3 requires a **Navigation Document** (``nav.xhtml``) for the table of contents.

UmbraEdit generates:
- **TOC** — All chapters/scenes (heading levels 1–3)
- **Landmarks** — Front matter, body matter, back matter
- **Page list** — If page breaks defined

Generated from heading structure (``## Chapter``, ``### Scene``).


Fonts
=====

**Default:** System fonts (Georgia, Arial, etc.) — no embedding.

**Custom fonts** (if **Embed Fonts** enabled):

1. Add font files (``.ttf``, ``.otf``, ``.woff``, ``.woff2``) to Asset Manager (role:
   ``other``).
2. In template/CSS, reference via ``@font-face``.
3. **Subsetting** — Only used glyphs embedded (smaller EPUB).
4. **Licensing** — Ensure font license permits EPUB embedding.

Default fonts (no embedding): Georgia (body), Arial (headings) — widely available on readers.


Images
======

- Referenced via ``[image:assetId|Caption]`` → converted to ``<figure>`` with ``<figcaption>``
- Copied to ``OEBPS/images/`` with SHA-256 filenames
- **Max width:** ``max-width: 100%`` (responsive)
- **Formats:** PNG, JPEG, SVG, WebP (SVG preserved as SVG)
- **Alt text** = caption (accessibility)


Footnotes & Endnotes
====================

- Markdown footnotes (``[^1]`` / ``[^1]: Text``) → EPUB 3 endnotes
- Rendered as pop-up footnotes (``<aside epub:type="footnote">``) on supporting readers
- Back-links from note to reference


Accessibility
=============

- **Semantic HTML5** — ``<nav>``, ``<main>``, ``<article>``, ``<section>``, ``<aside>``
- **ARIA roles** — ``role="doc-chapter"``, ``doc-part``, ``doc-footnote``, etc.
- **Language** — ``lang`` attribute from ``book.language``
- **Image alt text** — From caption
- **TOC** — Navigation document with proper structure
- **Reading order** — Spine matches logical reading order


Validation
==========

Run **Tools → Run Checks** (or ``epubcheck`` directly):

.. code-block:: bash

   epubcheck build/epub/book.epub

Checks:
- EPUB 3.0 / 3.0.1 / 3.3 compliance
- OPF / NCX / NAV validity
- Metadata completeness
- Manifest / spine consistency
- Image references
- Font embedding
- Accessibility (basic)

**Tools → Run Checks** runs ``epubcheck`` if installed; otherwise basic internal validation.


Output
======

- **Publish package:** ``epub/book.epub`` in ``publish/<retailer>/<edition>/``
- **Build output:** ``build/epub/book.epub``
- **Standalone build:** ``python -m umbraedit build-epub``


Troubleshooting
===============

| Issue | Solution |
|-------|----------|
| "epubcheck not found" | Install: ``brew install epubcheck`` / ``apt install epubcheck`` |
| "Cover validation failed" | Check aspect ratio (1:1.6), min 2560×1600, JPEG/PNG, <10MB |
| "Font not embedded" | Check font license; enable "Embed Fonts" in settings |
| "CSS not applied" | Check custom CSS path; validate CSS syntax |
| "TOC missing entries" | Check heading levels (## for chapters, ### for scenes) |
| "epubcheck: OPF validation error" | Check metadata fields (required: title, creator, language, identifier) |
| "Image not found" | Asset Manager → verify asset exists, referenced correctly |
| "CSS validation error" | Validate custom CSS; remove vendor prefixes if needed |


Next Steps
==========

- :doc:`publishing` — Publish package (includes EPUB)
- :doc:`print-pdf` — Print PDF generation
- :doc:`audiobook-package` — Audiobook package
- :doc:`build-formats` — Build format configuration
- :doc:`../../umbra/book-data/covers` — EPUB cover specifications
- :doc:`../../tutorials/publish` — Publish tutorial