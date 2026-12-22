Audiobook Package
=================

.. _umbra_output_audiobook_package:

The **Audiobook Package** is a complete, self-contained deliverable for audiobook production
and distribution. It contains all utterances, voice matrices, pronunciation lexicon, cover,
and manifest — everything needed to synthesize or distribute an audiobook.

When Is It Built?
=================

- **Manuscript Build** → **Build Audiobook** (Tools menu)
- **Publish Package** build (includes audiobook if enabled)
- CLI: ``python -m umbraedit audio-book <edition_id>``

The package is created for the current edition (``main`` for primary, or a translation
edition like ``zh-Hans``).


Package Structure
=================

.. code-block:: text

   audio/<edition_id>/
   ├── manifest.json          # Package manifest with SHA-256
   ├── cover.jpg              # Audiobook cover (square)
   ├── chapters/              # Per-chapter utterance JSONL
   │   ├── ch01.jsonl
   │   ├── ch02.jsonl
   │   └── ...
   ├── voices/                # Voice matrix files (.uvmx)
   │   ├── v_abc123.uvmx
   │   └── ...
   ├── lexicon.en.pls         # Pronunciation lexicon (PLS/XML)
   ├── lexicon.en.json        # Pronunciation lexicon (JSON)
   ├── voices.json            # Voice registry (code → asset)
   ├── characters.json        # Character info for manifest
   ├── tones.json             # Tone definitions
   └── checks.json            # Gate report (audio gates)


manifest.json
=============

Master manifest with SHA-256 integrity:

.. code-block:: json

   {
     "v": 1,
     "editionId": "zh-Hans",
     "createdAt": "2026-01-15T10:30:00Z",
     "tool": "UmbraEdit",
     "book": "My Novel",
     "edition": "zh-Hans",
     "language": "zh-Hans",
     "files": [
       { "path": "chapters/ch01.jsonl", "sha256": "a1b2...", "category": "chapter", "size": 45231, "utterances": 47 },
       { "path": "voices/v_abc123.uvmx", "sha256": "c3d4...", "category": "voiceMatrix", "size": 2457600 },
       { "path": "cover.jpg", "sha256": "e5f6...", "category": "cover", "size": 1024000 }
     ]
   }

Verify: ``sha256sum -c manifest.json``


chapters/*.jsonl
================

Each chapter = one JSONL file (one utterance per line):

.. code-block:: json

   {"id":"01H...","text":"The rain fell steadily...","speaker":"narrator","voice":"v_narrator","pause_after_ms":600,"attribution":[],"pron":[],"kind":"narration","tone":null,"toneI":0,"lang":"en","content_hash":"a1b2c3d4"}
   {"id":"01H...","text":"\"I'm not sure,\" [attr]said Alice.[/attr]","speaker":"alice","voice":"v_abc123","pause_after_ms":250,"attribution":[{"start":12,"end":28,"text":"said Alice"}],"pron":[],"kind":"dialogue","tone":"calm","toneI":1,"lang":"en","content_hash":"e5f6g7h8"}

**Utterance fields:**

| Field | Description |
|-------|-------------|
| ``id`` | ULID (unique) |
| ``text`` | Text to speak |
| ``speaker`` | Character tag or ``narrator`` |
| ``voice`` | Voice matrix code (e.g., ``v_abc123``) |
| ``pause_after_ms`` | Pause after utterance |
| ``attribution`` | Attribution spans (start, end, text) |
| ``skip`` | ``"attribution"`` if dropped |
| ``pron`` | Pronunciation spans (start, end, tag, respelling, IPA) |
| ``kind`` | ``dialogue`` \| ``narration`` \| ``attribution`` |
| ``tone`` | Tone key (dialogue) |
| ``toneI`` | Tone intensity (1–3) |
| ``lang`` | BCP 47 language |
| ``content_hash`` | SHA-256 of source text (staleness) |


voices/*.uvmx
=============

Voice matrix binaries (``.uvmx``), one per unique voice code used in the edition.

- Stored in Asset Store (role: ``voiceMatrix``)
- Copied to package for self-contained delivery
- Referenced by ``voice`` code in utterances and ``voices.json``


voices.json
===========

Voice registry mapping codes to assets:

.. code-block:: json

   {
     "v": 1,
     "voices": {
       "v_abc123": {
         "code": "v_abc123",
         "label": "Alice - Calm Narrator",
         "engine": "piper",
         "languages": ["en", "en-US"],
         "assetId": "a1b2c3d4",
         "usedBy": ["alice", "narrator"]
       }
     }
   }


characters.json
===============

Character info for manifest/cover credits:

.. code-block:: json

   {
     "v": 1,
     "characters": [
       { "tag": "alice", "name": "Alice Liddell", "voiceCode": "v_abc123", "kind": "character", "slot": 1 },
       { "tag": "narrator", "name": "Narrator", "voiceCode": "v_narrator", "kind": "narrator" }
     ]
   }


tones.json
==========

Tone definitions used in the edition:

.. code-block:: json

   {
     "v": 1,
     "tones": [
       { "key": "calm", "label": "Calm", "appliesTo": "both", "audioHint": "steady, even pace", "order": 10 },
       { "key": "angry", "label": "Angry", "appliesTo": "dialogue", "audioHint": "higher pitch, faster, louder", "order": 20 }
     ]
   }


lexicon.en.pls / .json
======================

Pronunciation lexicon for TTS engines (from :doc:`../../umbra/names-and-voices/pronunciation`):

- **PLS/XML** — W3C standard for TTS engines (Amazon Polly, Google Cloud TTS, etc.)
- **JSON** — Lightweight equivalent

Generated by **Tools → Export Lexicon** during package build.


cover.jpg
=========

Audiobook cover (square, 2400–3200px, JPEG/PNG). Required for audiobook format.


checks.json
===========

Audio gate report (same format as ``checks.json`` in publish package):

.. code-block:: json

   {
     "v": 1,
     "passed": true,
     "gates": [
       { "id": "speakerUnassigned", "scope": "audio", "severity": "block", "status": "pass" },
       { "id": "voiceMatrixMissing", "scope": "audio", "severity": "block", "status": "pass" }
     ],
     "summary": { "passed": 8, "failed": 0, "advisory": 1 }
   }


Building the Audiobook Package
==============================

**UI:** Tools → Build Audiobook → Select edition → Build

**CLI:**

.. code-block:: bash

   python -m umbraedit audio-book zh-Hans --output ./audio

**Prerequisites (validated by audio gates):**

| Gate | Severity | Requirement |
|------|----------|-------------|
| ``speakerUnassigned`` | Block | All dialogue has speaker |
| ``voiceMatrixMissing`` | Block | All speakers have ``voice_matrix`` |
| ``voiceMatrixCorrupt`` | Block | All ``.uvmx`` files valid |
| ``voiceMatrixLangMismatch`` | Advisory | Voice language ≠ edition language |
| ``utteranceStale`` | Advisory | No stale utterances |
| ``attribDropSameVoice`` | Block | Attribution drops reviewed |

Run **Tools → Run Checks** (audio scope) before building.


Using the Package
=================

**For TTS Pipeline:**

1. Extract package.
2. Feed ``chapters/*.jsonl`` to TTS engine (utterance → audio).
3. Use ``voices/*.uvmx`` for voice selection.
4. Use ``lexicon.en.pls`` for pronunciation.
5. Assemble audio files → master audiobook.

**For Human Narration:**

1. Voice actors use ``chapters/*.jsonl`` as script.
2. ``voices/*.uvmx`` as reference for voice matching.
3. ``lexicon`` for pronunciation guidance.
4. Record → assemble → master.

**For Distribution:**

- Audible/ACX: Upload audio files + ``manifest.json`` + ``cover.jpg``
- Findaway Voices: Same
- Authors Republic: Same
- Direct: Distribute package as-is (self-contained)


Validation
==========

Run **Tools → Run Checks** (audio scope) or ``sha256sum -c manifest.json``.

The package is **self-verifying** — every file's SHA-256 in manifest.


Next Steps
==========

- :doc:`../../umbra/names-and-voices/speakers` — Speaker authoring
- :doc:`../../umbra/names-and-voices/voices` — Voice matrix management
- :doc:`../../umbra/names-and-voices/pronunciation` — Pronunciation & lexicon
- :doc:`../../tutorials/prepare-an-audiobook` — Audiobook tutorial
- :doc:`publishing` — Publish package (includes audiobook)
- :doc:`../../umbra/reference/voice-matrix-format` — .uvmx format