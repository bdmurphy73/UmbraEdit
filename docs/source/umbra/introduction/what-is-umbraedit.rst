What is UmbraEdit?
==================

UmbraEdit is a **plain text editor designed for writing novels** assembled from individual text documents. It uses a minimal formatting syntax inspired by Markdown, and adds a metadata syntax for comments, synopsis, and cross-referencing. It is designed to be a simple text editor that allows for easy organisation of text and notes, using human readable text files as storage for robustness.

UmbraEdit is a **fork of novelWriter** (by Veronica Berglyd Olsen) that adds audiobook production capabilities, translation workflows, and a modernised codebase.

.. figure:: images/Main_scrn_Scene1.png
   :class: dark-light
   :align: center
   :width: 500

   UmbraEdit main window showing project tree, editor, and viewer panes.

Who Is It For?
--------------

- **Novelists** who want a distraction-free writing environment with plain text files
- **Audiobook producers** who need speaker attribution, tone control, and pronunciation management
- **Translators** working on book translations with paragraph alignment and guide documents
- **Series authors** managing shared characters, places, and voices across multiple books
- **Writers** who prefer version control (Git) friendly, human-readable file formats

Key Philosophy
--------------

1. **Plain text first** — Your words live in ``.md`` files you can read with any editor, version control with Git, and process with standard tools.

2. **Structure through organisation** — Not through proprietary formats. Your project is a folder of text files and JSON sidecars.

3. **Audiobook-ready** — Speaker tags, tone markers, and pronunciation guides are first-class citizens, not afterthoughts.

4. **Translation-native** — Editions, paragraph alignment, and guide documents make translation a structured workflow, not a file-copying exercise.

5. **Extensible** — Page types, metadata variables, and character tokens let you build front/back matter templates that adapt to each output format.

What You Get
------------

| Feature | Description |
|---------|-------------|
| **Project Tree** | Organise chapters, scenes, notes, and research in a drag-and-drop tree |
| **Editor & Viewer** | Split-pane editing with live preview; focus mode for distraction-free writing |
| **Metadata** | Book title, author, ISBN, formats, custom variables — per format, per edition |
| **Character Sheets** | Entities with aliases, attributes, slots, and pronunciation |
| **Speaker Authoring** | Annotate dialogue with ``%Voice:`` lines; chips show who speaks |
| **Tone & Attribution** | Per-paragraph tone markers; ``[attr]`` spans for dialogue attribution |
| **Pronunciation** | Respellings, IPA, and lexicon export for TTS engines |
| **Voice Matrix** | Definitive voice binaries (``.uvmx``) stored per character |
| **Translation** | Editions with paragraph alignment, guide analysis, and glossary |
| **DOCX Import** | Convert Word manuscripts with heading detection, scene splitting, and proposals |
| **Sync** | UmbraStore server for multi-device sync with conflict resolution |
| **Publish Package** | ``manuscript.md`` + assets + covers + audio + metadata + SHA-256 manifest |
| **Audiobook Build** | Utterance derivation, voice matrix copying, lexicon export, manifest |

How It Differs from novelWriter
-------------------------------

UmbraEdit originated as a fork of novelWriter 2.x. Key additions:

| Area | novelWriter | UmbraEdit |
|------|-------------|-----------|
| Audiobook | Not supported | Full pipeline: speaker tags, tone, voice matrix, utterance derivation, lexicon |
| Translation | Basic | Editions, alignment, guide documents, glossary, translation prompts |
| Sync | None | UmbraStore server with conflict resolution |
| DOCX Import | None | Full pipeline with review dialog |
| Metadata | Per project | Per format, per edition, with variables |
| Page Types | Fixed | Configurable typed pages with variants |
| Voice | Not applicable | Voice matrix (binary), speaker chips, pronunciation |
| Covers | Basic | Multi-format with validation (EPUB/audiobook/print) |

System Requirements
-------------------

- **OS:** Linux, macOS, Windows
- **Python:** 3.12+ (bundled in releases)
- **Qt:** 6.6+ (PyQt6)
- **Pandoc:** 3.x (for DOCX import, EPUB/PDF export)
- **Tectonic:** (for PDF via LaTeX, alternative to latexmk)
- **Storage:** Plain text files (``.md``) + JSON sidecars (``umbra/*.json``)

Getting Started
---------------

1. **Download** the latest release from `GitHub Releases <https://github.com/bdmurphy73/UmbraEdit/releases>`_
2. **Install** (see :doc:`installation`)
3. **Create your first project** (see :doc:`../tutorials/first-book`)
4. **Explore the interface** (see :doc:`tour`)

Useful Links
------------

* Website: https://umbratools.com/edit
* Documentation: https://umbratools.com/edit/docs
* Public Releases: https://github.com/bdmurphy73/UmbraEdit/releases
* Source Code: https://github.com/bdmurphy73/UmbraEdit
* Issue Tracker: https://github.com/bdmurphy73/UmbraEdit/issues
* Feature Discussions: https://github.com/bdmurphy73/UmbraEdit/discussions
* Internationalization: Through Umbra Audio