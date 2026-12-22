Translate a Book
================

.. _umbra_tutorials_translate_a_book:

This tutorial walks you through creating a **translation edition** of your book in UmbraEdit.
An edition is a separate project folder linked to your source project, with paragraph-level
alignment, translation guides, and LLM-assisted translation prompts.

Prerequisites
=============

- Completed source manuscript (at least one chapter)
- :doc:`first-book` tutorial completed
- UmbraStore server running (for sync) or local translation workflow


Step 1: Create an Edition
=========================

1. **Tools → Translation → Create Edition**
2. Enter:
   - **Edition ID**: Language code (e.g., ``zh-Hans``, ``es``, ``fr``, ``de``)
   - **Language**: BCP 47 code (same as Edition ID)
   - **Empty Text**: Check if you want blank documents (untranslated) vs. "untranslated" markers
4. Click **Create**.

UmbraEdit creates a sibling project folder:

.. code-block:: text

   MyNovel/                    # Source project
   MyNovel-ed-zh-Hans/         # Edition project
       ├── content/            # Documents (cloned from source)
       ├── umbra/
       │   ├── edition.json    # Edition metadata
       │   ├── metadata.json   # Edition-specific metadata (language, pending translations)
       │   ├── sheets.json     # Character sheets (copied, pron_status=todo)
       ├── tones.json          # Tone definitions (copied)
       └── ...

The edition is now a separate UmbraEdit project you can open independently.


Step 2: Explore the Edition Project
===================================

Open the edition project (``File → Open Project → MyNovel-ed-zh-Hans``).

Key differences from source:

- **Language** set to target (e.g., ``zh-Hans``) in Metadata → Book.
- **Edition panel** (Tools → Translation → Edition) shows:
  - **Pending metadata** — Book/format fields needing translation
  - **Document status** — untranslated / translated / stale
  - **Glossary** — Character name mappings
  - **Alignment** — Paragraph-level source↔target mapping
  - **Prompts** — Translation prompt templates

All documents start as **untranslated** (status in ``umbra/edition.json``).


Step 3: Translate Metadata
==========================

1. Open **Metadata** panel in the edition.
2. **Pending** tab shows fields needing translation:
   - ``book.title``, ``book.subtitle``, ``book.description``
   - ``book.keywords``, ``book.bisac``, ``book.audience``
   - ``custom.dedicationName``, etc.
   - Format-specific: publisher, publication date, price (if different)
3. Translate each field → click **Mark Translated** (removes from pending).
4. Format-specific covers may need replacement (e.g., localised cover art).


Step 4: Create Translation Guides
=================================

**Guide documents** (under **Translation Guide** root folder) provide context for translators
and LLMs:

1. Right-click **Translation Guide** → **Add Document**.
2. Select **Guide Type**: ``analysis``, ``style``, ``glossary``, ``language``, or ``note``.
3. Fill in keywords:
   - ``@guide: analysis`` — Paragraph-level intent, subtext, register
   - ``@guide: style`` — Tone, voice, formatting conventions
   - ``@guide: glossary`` — Term translations
   - ``@guide: language`` — Target-language specific guidance
   - ``@chapter: ch01`` — Links guide to specific chapter
   - ``@status: draft/approved``
   - ``@lang: zh-Hans``

**Analysis guides** include ``%Para:`` notes for paragraph-level instructions:

.. code-block:: md

   %Para: 5 h=a1b2c3d4 src=human

   Intent: Show Mara's hesitation.
   Subtext: She knows the truth but won't say it.
   Register: Intimate, internal monologue.
   Do not translate literally: "cold feet"
   Cultural: ...


Step 5: Translate Chapters
==========================

**Manual Translation:**

1. Open a chapter document in the edition.
2. Text shows as "untranslated" (or blank if created with Empty Text).
3. Translate paragraph by paragraph.
3. Save → status updates to **translated** in edition panel.

**LLM-Assisted Translation:**

1. **Tools → Translation → Build Prompt** for a chapter.
2. UmbraEdit builds a prompt with:
   - Style guide + language guide
   - Approved analysis for the chapter
   - Glossary (character name mappings)
   - Cast voices (speaker relationships, register)
   - Previous chapter tail (last 3 translated paragraphs)
   - Source paragraphs (numbered, with notes, voice info)
3. Copy prompt → paste into your LLM (ChatGPT, Claude, local model).
4. LLM returns JSON matching the output schema.
5. **Tools → Translation → Import Result** → paste JSON → validates & applies.
5. Chapter status → **translated**.

**Run Local Model:**

If you have a local LLM endpoint configured (Settings → Translation → Endpoint):

1. **Tools → Translation → Run Local** → selects chapter → runs automatically.
2. Result imported automatically (with validation).


Step 6: Manage Staleness
========================

If the **source manuscript changes** after you've translated:

1. Edition panel shows **stale** status for affected chapters.
2. **Tools → Translation → Retranslate Stale** → queues jobs for stale chapters only.
3. Re-translate (manual or LLM) → status → translated.

Staleness is detected by comparing:
- Source paragraph hash (content change)
- Guide analysis hash (analysis change)


Step 7: Handle Pronunciation & Glossary
=======================================

**Glossary** (character name mappings):

1. Edition panel → **Glossary** tab.
3. Entries auto-populated from character sheets (``name_target`` attribute).
4. Add target-language forms for each character.

**Pronunciation:**

1. Character sheets in edition have ``pron_status: todo`` initially.
2. Add respelling/IPA per language (see :doc:`../../umbra/names-and-voices/pronunciation`).
3. **Tools → Export Lexicon** → generates PLS/XML + JSON for TTS.


Step 8: Build Translated Outputs
=================================

Build the edition like any project:

- **Manuscript Build** → Paperback/EPUB in target language
- **Build Audiobook** → Audiobook in target language (uses edition's voice matrices)
- **Publish Package** → Complete package with translated metadata, covers, content

The edition builds independently — source project unchanged.


Sync with Source (Optional)
===========================

If using **UmbraStore** for multi-device sync:

1. Connect both source and edition to the same UmbraStore project (or linked projects).
2. **Tools → Sync → Push/Pull** keeps both in sync.
3. Edition's ``edition.json`` tracks source project ID for conflict detection.

See :doc:`work_on_two_devices` and :doc:`../../admin/connecting_to_a_store`.


Quality Checklist Before Publishing
===================================

- [ ] All metadata translated (no pending fields)
- [ ] All chapters translated (no untranslated/stale)
- [ ] Glossary complete (all characters have target names)
- [ ] Pronunciation done for target language
- [ ] Cover localised (if needed)
- [ ] Format metadata correct (ISBN, publisher, date for target market)
- [ ] Manuscript build passes (Paperback, EPUB)
- [ ] Audiobook builds (if applicable)


Troubleshooting
===============

| Issue | Solution |
|-------|----------|
| "Edition not showing in project list" | Open the edition folder directly (File → Open Project) |
| "Stale chapters not detected" | Run Tools → Translation → Retranslate Stale |
| "Prompt too long for LLM" | Split chapter into smaller documents |
| "Glossary not applying" | Check ``name_target`` attribute on character sheets |
| "LLM output invalid JSON" | Re-run with stricter prompt or validate before import |
| "Alignment lost after edit" | Re-run alignment (Tools → Translation → Align) |


Next Steps
==========

- :doc:`../../umbra/translation/guide` — Translation guide documents
- :doc:`../../umbra/translation/editions` — Edition management
- :doc:`../../umbra/translation/translation-prompts` — Prompt templates
- :doc:`../../umbra/series-and-import/importing-a-word-manuscript` — Import translated DOCX
- :doc:`work_on_two_devices` — Multi-device sync