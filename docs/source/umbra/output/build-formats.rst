Build Formats
=============

.. _umbra_output_build_formats:

UmbraEdit supports building your manuscript into multiple output formats. Each format has
its own pipeline, configuration, and output location.

Supported Formats
=================

| Format | Pipeline | Output | Use Case |
|--------|----------|--------|----------|
| **HTML** | Pandoc → HTML | ``build/html/<lang>/`` | Preview, web, documentation |
| **EPUB** | Pandoc → EPUB 3 | ``epub/book.epub`` | Ebook distribution |
| **Print PDF** | Pandoc → LaTeX/Tectonic/Typst | ``print/book-print.pdf`` | Print-on-demand, offset |
| **Audiobook** | Utterance derivation + TTS | ``audio/<edition>/`` | Audiobook production |
| **Publish Package** | All above + packaging | ``publish/<retailer>/<edition>/`` | Distribution |


Enabling Formats
=================

In the **Metadata** panel, each format has an **Enabled for Publishing** checkbox.
Only enabled formats are built and included in the publish package.

| Format | Metadata Tab | Required Fields |
|--------|--------------|-----------------|
| Paperback | Paperback | ISBN, Publisher, Pub Date, Trim, Paper, Page Count, Cover |
| Hardback | Hardback | ISBN, Publisher, Pub Date, Trim, Paper, Page Count, Binding, Cover |
| EPUB | EPUB | ISBN, Publisher, Pub Date, Cover |
| Audiobook | Audiobook | ISBN, Publisher, Pub Date, Narrator, Cover |

Formats can be enabled/disabled per edition (translation editions can have different
enabled formats).


Build Commands
==============

**UI:** Tools → Manuscript Build → Select Format → Build

**CLI:**

.. code-block:: bash

   # Build HTML (for all languages)
   python -m umbraedit build-html en es fr

   # Build PDF
   python -m umbraedit build-pdf en

   # Build EPUB
   python -m umbraedit build-epub en

   # Build Audiobook
   python -m umbraedit audio-book zh-Hans

   # Build Publish Package (all formats)
   python -m umbraedit publish --retailer kdp


Build Pipelines
===============

HTML (Documentation / Preview)
------------------------------

**Pipeline:** Markdown → Pandoc → HTML

- **Theme:** pydata-sphinx-theme (for docs) or custom
- **Output:** ``dist_doc/html/<lang>/``
- **Use:** Preview, documentation site, web

EPUB
----

**Pipeline:** Markdown → Pandoc → EPUB 3.0

- **Template:** Custom EPUB template + CSS
- **Post-processing:** Metadata injection, font embedding, cover, nav.xhtml
- **Validation:** epubcheck
- **Output:** ``epub/book.epub``

Print PDF
---------

**Pipeline:** Markdown → Pandoc → LaTeX → Tectonic/latexmk **OR** Typst

- **Template:** Custom LaTeX or Typst template
- **Cover:** Wraparound PDF (front + spine + back)
- **Validation:** Page count, trim size, DPI, embedded fonts, bleed
- **Output:** ``print/book-print.pdf``

Audiobook
---------

**Pipeline:** Utterance derivation → JSONL → TTS / Human narration

- **Utterance derivation:** ``deriveUtterances()`` from manuscript
- **Voice matrices:** Loaded from Asset Store (role: voiceMatrix)
- **Lexicon:** Pronunciation PLS/XML + JSON
- **Output:** JSONL per chapter + manifest + voice matrices + lexicon

Publish Package
---------------

**Pipeline:** All enabled formats → Package assembly

1. Run all enabled format builds
2. Collect outputs
3. Generate ``manifest.json`` (SHA-256)
4. Generate ``metadata.json``, ``checks.json``
4. Copy covers, assets, audio to package folder
5. Validate manifest (SHA-256)
6. Validate manuscript.md with Pandoc

Output: ``publish/<retailer>/<edition>/``


Configuration
=============

Each format has settings in **Settings → Build**:

HTML
----

.. csv-table:: HTML Build Settings
   :header: "Setting", "Description"
   :widths: 30, 70

   "Theme", "pydata-sphinx-theme (docs) or custom"
   "Custom CSS", "Path to custom CSS"
   "Language", "Language to build (or all)"
   "Output Dir", "Default: dist_doc/html/<lang>/"

EPUB
----

.. csv-table:: EPUB Build Settings
   :header: "Setting", "Description"
   :widths: 30, 70

   "Template", "Custom EPUB template path"
   "CSS", "Custom CSS path"
   "Font Family", "Body font"
   "Heading Font", "Heading font"
   "Embed Fonts", "Embed fonts as subset (on/off)"
   "TOC Depth", "Heading levels in nav (1-4)"
   "Cover", "Use format cover (on/off)"

Print PDF
---------

.. csv-table:: Print PDF Build Settings
   :header: "Setting", "Description"
   :widths: 30, 70

   "Pipeline", "latex (Tectonic/latexmk) or typst"
   "Template", "Custom LaTeX/Typst template path"
   "Font Family", "Body font"
   "Font Size", "Base size (e.g., 11pt)"
   "Line Height", "Leading multiplier"
   "Margins", "Inner, outer, top, bottom (mm)"
   "Bleed", "Override default 3.175 mm"
   "Page Numbers", "Position, format"
   "Running Heads", "Enable/disable"
   "Chapter Start", "right (recto) or any"
   "Drop Caps", "Enable for chapter openings"
   "Scene Separator", "* * * / --- / custom"

Audiobook
---------

.. csv-table:: Audiobook Build Settings
   :header: "Setting", "Description"
   :widths: 30, 70

   "Min Pause (ms)", "Default pause between utterances"
   "Paragraph Pause (ms)", "Pause after paragraph"
   "Scene Break Pause (ms)", "Pause after scene break"
   "Default Narrator Voice", "Voice code for narration"
   "TTS Endpoint", "Local/remote endpoint URL"
   "TTS Model", "Model name"
   "TTS Temperature", "Sampling temperature"


Language-Specific Builds
========================

- **HTML:** Build per language (``dist_doc/html/en/``, ``dist_doc/html/es/``, etc.)
- **EPUB/PDF/Audiobook:** Built per edition (each edition = one language)
- **Publish Package:** Built per edition per retailer

The source project (``main`` edition) is the source language. Translation editions
(``ed-zh-Hans``, ``ed-es``, etc.) build their own outputs.


Build Output Locations
======================

.. csv-table:: Build Output Locations
   :header: "Format", "Build Output", "Publish Package"
   :widths: 20, 40, 40

   "HTML", "dist_doc/html/<lang>/", N/A (docs only)
   "EPUB", "epub/book.epub", "publish/<retailer>/<edition>/epub/book.epub"
   "Print PDF", "print/book-print.pdf", "publish/<retailer>/<edition>/print/book-print.pdf"
   "Audiobook", "audio/<edition>/", "publish/<retailer>/<edition>/audio/"
   "HTML (docs)", "dist_doc/html/en/", "N/A"


Validation
==========

Each format build ends with validation:

| Format | Validation |
|--------|------------|
| HTML | Link check, HTML validity |
| EPUB | epubcheck (if installed) |
| Print PDF | Page count, trim size, DPI, fonts embedded, bleed |
| Audiobook | Gate checks (speaker, voice matrix, utterance staleness) |
| Publish Package | All format validations + manifest SHA-256 + Pandoc manuscript.md |

Run **Tools → Run Checks** to validate without building.


Build Artifacts
===============

Build artifacts are stored in the project's ``build/`` directory:

.. code-block:: text

   build/
   ├── html/
   │   └── en/
   │       ├── index.html
   │       ├── _static/
   │       └── ...
   ├── epub/
   │   └── book.epub
   ├── print/
   │   └── book-print.pdf
   ├── latex/          # LaTeX intermediate (if LaTeX pipeline)
   ├── audio/
   │   └── <edition>/
   │       ├── chapters/
   │       ├── voices/
   │       └── manifest.json
   └── gettext/        # Translation .pot/.po files


Cleaning Build Artifacts
========================

**Tools → Clean Build Artifacts** removes ``build/`` directory.

CLI: ``python -m umbraedit clean-assets`` (also cleans ``dist_doc/``, ``publish/``).


Continuous Integration
======================

For CI/CD pipelines (GitHub Actions, GitLab CI, etc.):

.. code-block:: yaml

   # .github/workflows/build.yml
   - name: Build Docs
     run: |
       python -m umbraedit build-html en
   
   - name: Build EPUB
     run: |
       python -m umbraedit build-epub en
   
   - name: Build Print PDF
     run: |
       python -m umbraedit build-pdf en
   
   - name: Validate EPUB
     run: |
       epubcheck build/epub/book.epub
   
   - name: Validate PDF
     run: |
       python -m umbraedit validate-pdf build/print/book-print.pdf

The CLI exits with non-zero on build failure, suitable for CI.


Next Steps
==========

- :doc:`publishing` — Publish package
- :doc:`print-pdf` — Print PDF generation
- :doc:`epub` — EPUB generation
- :doc:`audiobook-package` — Audiobook package
- :doc:`../../tutorials/publish` — Publish tutorial
- :doc:`../../umbra/book-data/covers` — Cover specs per format