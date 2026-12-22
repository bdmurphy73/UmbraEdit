Print PDF
=========

.. _umbra_output_print_pdf:

The **Print PDF** build generates a print-ready PDF for paperback and hardback formats.
It uses a LaTeX/Tectonic or Typst pipeline (configurable) to produce a PDF with proper
trim size, bleed, margins, page numbers, running heads, and embedded fonts.

Prerequisites
=============

- **Paperback** and/or **Hardback** format enabled in Metadata
- Valid **covers** for print formats (PDF preferred, 300 DPI, wraparound)
- **Trim size**, **page count**, **paper type** set in format metadata
- **Pandoc** + **Tectonic** (or ``latexmk``) installed for LaTeX pipeline
- **Typst** installed for Typst pipeline (alternative)


Build Pipeline
==============

1. **Manuscript → Markdown** — Full manuscript rendered (front matter + novel + back matter)
2. **Markdown → LaTeX/Typst** — Pandoc converts to LaTeX or Typst
3. **LaTeX → PDF** — Tectonic (or ``latexmk``) compiles to PDF
   OR **Typst → PDF** — Typst compiles directly to PDF
4. **Validation** — PDF checked for:
   - 300 DPI minimum
   - Correct trim size + bleed
   - Embedded fonts (subsetted)
   - Page count matches metadata
5. **Output** → ``print/book-print.pdf`` (in publish package) or ``build/latex/``

The pipeline is configured in **Settings → Build → Print PDF**.


LaTeX Pipeline (Default)
========================

**Tools:** Pandoc → Tectonic (or ``latexmk``)

**Template:** Custom LaTeX template (``umbraedit/umbra/templates/print.latex``) with:

- **Trim size** from format metadata (``trim`` field, e.g., ``5.5x8.5``)
- **Bleed** (3.175 mm) added to page dimensions
- **Margins** — inner/outer/gutter calculated from page count and binding
- **Page numbers** — bottom center (configurable)
- **Running heads** — book title / chapter title (configurable)
- **Chapter openings** — right-hand pages, with drop caps option
- **Scene separators** — ``* * *`` or custom
- **Fonts** — Embedded subset (Latin Modern default, custom via template)
- **Hyphenation** — Language-aware (from book language)

**Cover:** Wraparound PDF (front + spine + back) included as first page.


Typst Pipeline (Alternative)
============================

**Tool:** Typst (faster, modern)

**Template:** ``umbraedit/umbra/templates/print.typ``

Advantages:
- Faster compilation
- Native UTF-8, better font handling
- Simpler template syntax

Same output quality as LaTeX pipeline.


Configuration
=============

**Settings → Build → Print PDF:**

| Setting | Description |
|---------|-------------|
| **Pipeline** | ``latex`` (Tectonic) or ``typst`` |
| **Engine** | ``tectonic`` / ``latexmk`` / ``typst`` |
| **Template** | Custom template path (override default) |
| **Font Family** | Main text font (must be installed) |
| **Font Size** | Base size (e.g., 11pt) |
| **Line Height** | Leading multiplier |
| **Margins** | Inner, outer, top, bottom (mm) |
| **Bleed** | Override default 3.175 mm |
| **Page Numbers** | Position, format |
| **Running Heads** | Enable/disable, style |
| **Chapter Start** | ``right`` (recto) or ``any`` |
| **Drop Caps** | Enable for chapter openings |
| **Scene Separator** | ``* * *`` / ``---`` / custom |
| **Hyphenation** | Language (from book language) |
| **Widow/Orphan Control** | LaTeX penalty settings |

**Format Metadata (used by template):**

| Field | Used For |
|-------|----------|
| ``trim`` | Page size (e.g., ``5.5x8.5``) |
| ``pageCount`` | Spine width calculation |
| ``paper`` | Paper thickness (cream60, white60, etc.) |
| ``binding`` | Hardback: ``case`` (adds board thickness) |
| ``price`` | Not used in PDF |


Cover Requirements
==================

**Paperback / Hardback cover must be a PDF with:**

- **Wraparound layout:** Front cover + spine + back cover in one page
- **Dimensions:** Calculated from trim size, page count, paper thickness, bleed
- **300 DPI** minimum
- **CMYK** colour space (for print)
- **Spine text** — Title, author, publisher logo (centered on spine)
- **Barcode area** — Bottom right of back cover (ISBN-13 + price)

**Spine width calculation:**

.. code-block:: text

   spine_mm = pageCount × paperThickness_mm
   if hardback: spine_mm += 2 × boardThickness_mm (2.5 mm each side)

**Wraparound dimensions:**

.. code-block:: text

   width_mm  = 2 × trimWidth_mm + spine_mm + 2 × bleed_mm
   height_mm = trimHeight_mm + 2 × bleed_mm

At 300 DPI: pixels = mm × 300 / 25.4

UmbraEdit validates cover PDF MediaBox matches expected dimensions (±1 mm tolerance).


Font Embedding
==============

- **Default:** Latin Modern (open font, embedded subset)
- **Custom fonts:** Place ``.ttf``/``.otf`` in ``umbra/assets/`` (role: ``other``), reference in
  template via ``fontFamily`` setting.
- **Subsetting** — Only used glyphs embedded (smaller PDF).
- **Licensing** — Ensure font license permits embedding in commercial PDF.


Page Numbers & Running Heads
============================

**Default:**
- Page numbers: Bottom center, Arabic numerals
- Front matter: Roman numerals (i, ii, iii...)
- Body matter: Arabic (1, 2, 3...)
- Back matter: Continue Arabic

**Running heads:**
- Recto (right): Book title
- Verso (left): Chapter title (or author name)

Customisable in template.


Scene Separators
================

Default: ``* * *`` centered between scenes.

Customisable in **Settings → Build → Print PDF → Scene Separator**:
- ``* * *``
- ``---``
- ``***``
- Custom text/HTML


Hyphenation & Language
======================

- **Language** from ``book.language`` (BCP 47)
- **Hyphenation patterns** loaded for that language
- **Custom hyphenation** — Add ``hyphenation.tex`` to template directory


Widow/Orphan Control
====================

LaTeX penalties (in template):

.. code-block:: latex

   \widowpenalty=10000
   \clubpenalty=10000

Adjustable in template for tighter/looser control.


Output Validation
=================

After PDF generation, UmbraEdit validates:

1. **Page count** matches ``pageCount`` metadata (±2 pages)
2. **Trim size** matches MediaBox (±1 mm)
3. **Bleed** present (MediaBox ≥ trim + 2×bleed)
3. **Fonts embedded** (subset, not full)
4. **300 DPI** effective resolution for images
5. **Font subsetting** — no full fonts embedded
6. **Colour space** — CMYK for print (if configured)

Failed validation → build fails with details.


Troubleshooting
===============

| Issue | Solution |
|-------|----------|
| "Tectonic not found" | Install Tectonic (``brew install tectonic`` / ``cargo install tectonic``) |
| "LaTeX error: Font not found" | Install font or change ``Font Family`` setting |
| "Page count mismatch" | Check ``pageCount`` metadata vs. actual content |
| "Cover MediaBox mismatch" | Regenerate cover with correct wraparound dimensions |
| "Font not embedded" | Check font license; use open fonts (Google Fonts, etc.) |
| "Typst compile error" | Check template syntax; Typst version compatibility |
| "Widows/orphans" | Adjust ``\widowpenalty``/``\clubpenalty`` in template |


Next Steps
==========

- :doc:`publishing` — Publish package (includes print PDF)
- :doc:`epub` — EPUB generation
- :doc:`../../umbra/book-data/covers` — Print cover specifications
- :doc:`../../umbra/book-data/metadata` — Format metadata fields
- :doc:`../../tutorials/publish` — Publish tutorial