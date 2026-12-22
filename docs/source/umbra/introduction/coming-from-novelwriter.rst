Coming from novelWriter
=======================

If you're a novelWriter user, this guide highlights what's familiar, what's changed, and what's new in UmbraEdit.

What's the Same
---------------

| Feature | Status |
|---------|--------|
| **Project format** | Compatible — ``.md`` files, ``UEProject.UEx`` tree, ``umbra/`` sidecars |
| **Markdown syntax** | Same headings, bold, italic, lists, code blocks |
| **Document classes** | Novel, Note, Guide — same behavior |
| **Project tree** | Drag-and-drop, folders, same context menu |
| **Editor** | Same shortcuts, syntax highlighting, viewer pane |
| **Metadata** | Book title, author, language, etc. in ``umbra/metadata.json`` |
| **Character sheets** | ``umbra/sheet.json`` with tags, aliases, attributes |
| **Build** | ``Ctrl+B`` → manuscript.md with front/body/back matter |
| **Export** | HTML, Markdown, ODT, DOCX via Pandoc |
| **Settings** | Same preferences dialog structure |
| **Version control** | Git-friendly plain text files |

What's New in UmbraEdit
-----------------------

### Audiobook Production (Major)

| Feature | Description |
|---------|-------------|
| **Speaker authoring** | Annotate dialogue with ``%Voice: spk=alice``; gutter chips show who speaks |
| **Tone control** | Per-paragraph ``tone`` and ``ntone`` (narration tone) with intensity 1-3 |
| **Attribution** | ``[attr]said Alice.[/attr]`` spans for dialogue tags |
| **Voice matrix** | Definitive ``.uvmx`` binaries per character; stored in asset store |
| **Pronunciation** | Respellings, IPA, lexicon export (PLS/XML + JSON) |
| **Utterance derivation** | Automatic split into utterances with speaker, tone, attribution |
| **Audiobook build** | Manifest + utterances + voice matrices + lexicon + cover |

### Translation Workflow (Major)

| Feature | Description |
|---------|-------------|
| **Editions** | Separate project folders (``MyBook-ed-zh-Hans/``) linked to source |
| **Paragraph alignment** | Source ↔ target paragraph mapping for review |
| **Guide documents** | Analysis (intent/subtext/register), style, glossary, language |
| **Glossary** | Character name mappings with pronunciation |
| **Translation prompts** | Templated LLM prompts with style guide, analysis, glossary, cast |
| **Staleness detection** | Source hash / analysis hash comparison |

### DOCX Import (Major)

| Feature | Description |
|---------|-------------|
| **Full pipeline** | Intake → prepass → Pandoc convert → classify → split → syntax → propose → output |
| **Review dialog** | Tree view, text pane, findings / characters / metadata / page types tabs |
| **Atomic commit** | Pre-migration snapshots, undo import command |
| **Proposals** | Characters, metadata, page types, heading styles |

### Enhanced Metadata (Major)

| Feature | novelWriter | UmbraEdit |
|---------|-------------|-----------|
| **Formats** | Basic | Per format: ISBN, publisher, pub date, price, trim, paper, cover |
| **Editions** | No | Per edition metadata, variables, pending translations |
| **Variables** | No | ``{{book.title}}``, ``{{formats.paperback.isbn}}``, ``{{custom.key}}`` |
| **Custom fields** | Limited | Arbitrary ``custom.*`` namespace |

### Page Types System (Major)

| Feature | novelWriter | UmbraEdit |
|---------|-------------|-----------|
| **Front/back matter** | Fixed set | Configurable JSON schemas |
| **Fields** | Fixed | Custom fields with types, ``from`` metadata paths, help text |
| **Templates** | Fixed | Per-format variants with Jinja2-like rendering |
| **Variants** | No | Print / EPUB / Audio specific overrides |
| **Build config** | Fixed | ``newPageBefore``, ``headingStyle``, ``generated``, ``spoken`` |

### Assets & Covers (Enhanced)

| Feature | novelWriter | UmbraEdit |
|---------|-------------|-----------|
| **Images** | File references | Content-addressed (SHA-256), deduped, role-based |
| **Covers** | Basic | Multi-format with validation (EPUB aspect, audiobook square, print DPI/wraparound) |
| **Voice matrices** | N/A | Stored as assets (role: voiceMatrix) |

### Sync (New)

| Feature | Description |
|---------|-------------|
| **UmbraStore** | Lightweight sync server (HTTP + JSON) |
| **Outbox** | Operation log (doc.put, tree.put, sidecar.put) |
| **Three-way merge** | Base / ours / theirs for concurrent edits |
| **Conflicts** | Stored for manual resolution |
| **Sidecar sync** | Set-union merge for sheet.json, metadata.json, etc. |

### Gates / Quality Checks (Enhanced)

| Feature | Description |
|---------|-------------|
| **Rule engine** | Scope-based (project, edition, chapter), advisory/block |
| **Publish gates** | Run before publish package build |
| **Audio gates** | Run before audiobook build |
| **Extensible** | Add custom rules via Python |

What's Removed or Changed
-------------------------

| Removed / Changed | Reason |
|-------------------|--------|
| ``novelwriter`` package name | Renamed to ``umbraedit`` |
| Windows launcher (Inno Setup) | Not maintained; use installer |
| Some Preferences pages | Consolidated; UmbraEdit settings in own tab |
| ``novelwriter``-specific CLI | Replaced with ``umbraedit`` CLI |

Migration Checklist
-------------------

If you have an existing novelWriter project:

1. **Backup** your project folder
2. **Open in UmbraEdit** — it will read the ``UEProject.UEx`` and ``umbra/`` sidecars
3. **Check metadata** — new format fields appear in Project Settings → Book tab
4. **Enable formats** — paperback, hardback, epub, audiobook in Book tab
5. **Set covers** — add cover images per format (Book tab → Covers)
5. **Try annotate mode** — Alt+Shift+A on a dialogue chapter
6. **Run checks** — Tools → Run Checks (new gate engine)

File Compatibility
------------------

- ``.md`` files: **Fully compatible** — same Markdown, same ``%Voice:`` syntax (novelWriter treats as comment)
- ``UEProject.UEx``: **Readable** — UmbraEdit loads the tree; writes back on save
- ``umbra/metadata.json``: **Extended** — new fields added, old fields preserved
- ``umbra/sheet.json``: **Compatible** — new attrs (slot, voice_matrix, pron_status) added
- ``umbra/voices.json``: **New** — voice matrix registry (created on first voice use)
- ``umbra/tones.json``: **New** — tone definitions (created on first tone use)
- ``umbra/pages.json``: **New** — page type instances (created on first page creation)
- ``umbra/edition.json``: **New** — only for translation projects
- ``umbra/assets/``: **New** — content-addressed asset store

Key Terminology Changes
-----------------------

| novelWriter | UmbraEdit |
|-------------|-----------|
| Project | Project (same) |
| Document | Document (same) |
| Item class | Document class (same) |
| Character sheet | Entity sheet (same file, extended) |
| N/A | Voice matrix (``.uvmx``) |
| N/A | Edition (translation project) |
| N/A | Utterance (audio unit) |
| N/A | Speaker chip (gutter) |
| N/A | Annotate mode |

Where to Start
--------------

1. **Open your project** — File → Open Project
2. **Project Settings → Book** — Enable formats, add ISBNs, set covers
3. **Tools → Run Checks** — See the new gate engine in action
4. **Try a dialogue chapter** — Press Alt+Shift+A to enter annotate mode
5. **Create an edition** — Tools → Translation → Create Edition (if translating)
6. **Import a DOCX** — Tools → Import Manuscript (DOCX)... (if you have Word files)

Further Reading
---------------

- :doc:`what-is-umbraedit` — Overview
- :doc:`concepts` — Core concepts
- :doc:`../usage/introduction` — Basic usage
- :doc:`../tutorials/first-book` — Step-by-step first project
- :doc:`../umbra/names-and-voices/speakers` — Speaker authoring guide
- :doc:`../umbra/translation/guide` — Translation workflow
- :doc:`../umbra/series-and-import/importing-a-word-manuscript` — DOCX import