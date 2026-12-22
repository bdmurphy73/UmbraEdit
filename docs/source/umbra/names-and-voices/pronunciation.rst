Pronunciation
=============

.. _umbra_names_and_voices_pronunciation:

**Pronunciation** data tells TTS engines how to say names, places, and special terms. Each entity
can have multiple pronunciation entries (per language), stored as **respelling** (phonetic
approximation) and/or **IPA** (International Phonetic Alphabet).

Pronunciation data is stored in the entity sheet (``umbra/sheet.json``) and exported as a
**lexicon** (PLS/XML + JSON) for TTS engines during audiobook build.


Pronunciation Entry
===================

Each pronunciation entry has:

| Field | Description |
|-------|-------------|
| ``lang`` | BCP 47 language code (e.g., ``en``, ``en-US``, ``zh-Hans``, ``es``) |
| ``respelling`` | Phonetic respelling (e.g., "AL-iss", "see-OH-tah") |
| ``ipa`` | IPA transcription (e.g., ``/ˈæl.ɪs/``, ``/siˈoʊ.tə/``) |
| ``status`` | ``todo`` | ``done`` | ``native`` |

Stored in the entity's ``pronunciation`` attribute (list of entries) and ``pron_status`` (overall
status).


Adding Pronunciation
====================

**In the entity note:**

.. code-block:: md

   # Alice Liddell

   @tag: alice | Alice Liddell
   @attr: slot | 1
   @attr: fn | Alice
   @attr: ln | Liddell
   @attr: pronunciation | [{"lang": "en", "respelling": "AL-iss", "ipa": "/ˈæl.ɪs/", "status": "done"}, {"lang": "en-US", "respelling": "AL-iss", "ipa": "/ˈæl.əs/", "status": "done"}]
   @attr: pron_status | done

**In the Pronunciation dock (GUI):**

If your build includes the **Pronunciation** dock (GUI feature), you get a table per entity:

| Column | Description |
|--------|-------------|
| Kind | Entity kind (character, location, etc.) |
| Status | ``Missing`` / ``Mentioned`` filter |
| Respelling | Editable phonetic respelling |
| IPA | Editable IPA |
| Status | ``Missing`` / ``Mentioned`` / ``Written`` dropdown |
| Actions | **Mark as Written**, **Copy from Language** |

The dock filters entities by ``pron_status`` (Missing / Mentioned / Written) and shows mentions
per chapter.


Language Handling
=================

- **Primary language** from book metadata (``book.language``).
- **Per-entity languages** — each pronunciation entry has its own ``lang`` (BCP 47).
- **Editions** (translations) — each edition has its own language; pronunciation entries are
  per-edition (inherited from source, then localised).


Lexicon Export
==============

During audiobook build (or manually via **Tools → Export Lexicon**), UmbraEdit exports a
**lexicon** in two formats:

1. **PLS (XML)** — `W3C Pronunciation Lexicon Specification <https://www.w3.org/TR/pronunciation-lexicon/>`_ for TTS engines (Amazon Polly, Google Cloud TTS, etc.).
2. **JSON** — Lightweight equivalent for custom pipelines.

Export is triggered by:

- **Audiobook build** (automatic)
- **Tools → Export Lexicon** (manual)
- ``exportLexicon(projectPath, lang, outputPath)`` API

Output files: ``lexicon.{lang}.pls`` and ``lexicon.{lang}.json`` in the edition's ``audio/``
folder, included in the audiobook package manifest.


Pronunciation Status Workflow
=============================

``pron_status`` tracks progress:

| Status | Meaning |
|--------|---------|
| ``todo`` | Needs pronunciation (default for new entities) |
| ``done`` | At least one pronunciation entry complete |
| ``native`` | No pronunciation needed (common word in the language) |

**In the Pronunciation dock:**

- Filter: **Missing** (``todo``), **Mentioned** (mentioned in text but no pronunciation), **Written** (``done``/``native``).
- **Mark as Written** button → sets ``pron_status = done``.
- **Copy from Language** → copies pronunciation from another language entry for this entity.


Mention Detection
=================

UmbraEdit automatically detects which entities are **mentioned** in each chapter (scans for
``@pov``, ``@char``, ``@speaker``, ``{charN}``, ``@location``, ``@object``, ``@entity``,
``@mention``). The Pronunciation dock shows **mentions per chapter** so you can prioritise
pronunciation work for entities actually used in each chapter.


Lexicon Format (PLS)
====================

The PLS XML follows the W3C standard:

.. code-block:: xml

   <?xml version="1.0" encoding="UTF-8"?>
   <lexicon version="1.0" xmlns="http://www.w3.org/2005/01/pronunciation-lexicon"
            xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:schemaLocation="http://www.w3.org/2005/01/pronunciation-lexicon
                                http://www.w3.org/TR/2007/CR-pronunciation-lexicon-20071212/pls.xsd">
     <lexeme>
       <grapheme>Alice</grapheme>
       <phoneme alphabet="ipa" ph="/ˈæl.ɪs/"/>
     </lexeme>
     <lexeme>
       <grapheme>Alice</grapheme>
       <phoneme alphabet="x-htk-voxforge">AL-iss</phoneme>
     </lexeme>
   </lexicon>

- ``grapheme`` — the written form (entity tag or display name).
- ``phoneme`` — pronunciation; ``alphabet`` = ``ipa`` or vendor-specific (e.g., ``x-htk-voxforge`` for respelling).


JSON Lexicon Format
===================

.. code-block:: json

   {
     "v": 1,
     "language": "en",
     "entries": [
       { "grapheme": "Alice", "ipa": "/ˈæl.ɪs/", "respelling": "AL-iss" },
       { "grapheme": "Cthulhu", "ipa": "/kəˈθuːluː/", "respelling": "kuh-THOO-loo" }
     ]
   }


Pronunciation Preview (GUI)
===========================

If your build includes the **Preview** button (GUI feature), you can audition a pronunciation:

1. Set ``pron.previewCommand`` in settings (e.g., ``espeak-ng -v en-us -x``).
2. Click **Preview** in the Pronunciation dock → runs the command with the respelling/IPA.

No preview command is configured by default.


Series Bible and Editions
=========================

- **Series Bible** — Pronunciation entries in the bible are the base; books inherit and can
  override.
- **Editions** — Inherit source project's pronunciation; can add language-specific entries for
  the target language.

See :doc:`../series-and-import/series-bible` and :doc:`../translation/editions`.


Next Steps
==========

- :doc:`entity-sheets` — Where pronunciation data lives
- :doc:`tones` — Tone definitions
- :doc:`spoken-units` — How pronunciation flows into utterance derivation
- :doc:`../translation/editions` — Pronunciation in translation editions
- :doc:`../reference/voice-matrix-format` — Voice matrix stores pronunciation references