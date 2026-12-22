Voices
======

.. _umbra_names_and_voices_voices:

**Voices** in UmbraEdit are **voice matrices** — binary files (``.uvmx``) that encapsulate a
complete voice definition for a TTS engine: the model, speaker embedding, language, and
configuration. They are the **definitive voice** stored as a content-addressed asset (role:
``voiceMatrix``).

Unlike tones (which are stylistic modifiers), a voice matrix is a **complete, frozen voice
definition** that produces consistent audio output across builds and platforms.


Voice Matrix
============

A voice matrix (``.uvmx``) contains:

- **Engine identifier** (e.g., ``piper``, ``coqui``, ``bark``, ``xtts``)
- **Model reference** (model name/version/hash)
- **Speaker embedding** / speaker ID
- **Language** (BCP 47)
- **Configuration** (sample rate, speaker count, etc.)
- **Metadata** (label, creator, creation date, hash)

Voice matrices are **content-addressed** — stored in the Asset Store (``umbra/assets/``) by
SHA-256 hash, role ``voiceMatrix``. The same voice matrix file reused across projects/editions
is deduplicated automatically.


Voice Store
===========

The **Voice Store** (``umbra/voices.json``) is a registry mapping **voice codes** to asset IDs:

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
       },
       "v_def456": {
         "code": "v_def456",
         "label": "John - Gruff",
         "engine": "coqui",
         "languages": ["en"],
         "assetId": "e5f6g7h8",
         "usedBy": ["john"]
       }
     }
   }

- ``code`` — Short code (``v_`` + first 8 hex of SHA-256) used in ``%Voice:`` and entity
  ``voice_matrix`` attribute.
- ``assetId`` — Asset Store ID (SHA-256 prefix) pointing to the ``.uvmx`` file.
- ``usedBy`` — Entity tags using this voice.


Assigning a Voice to a Character
================================

In the entity note (Character sheet):

.. code-block:: md

   # Alice Liddell

   @tag: alice | Alice Liddell
   @attr: slot | 1
   @attr: voice_matrix | v_abc123

When you annotate dialogue with ``%Voice: spk=alice``, the system:

1. Looks up ``alice`` in the sheet → finds ``voice_matrix: v_abc123``.
2. Looks up ``v_abc123`` in ``voices.json`` → gets ``assetId``.
3. Loads ``.uvmx`` from Asset Store → passes to TTS engine for utterance synthesis.


Voice Picker Dock (GUI)
=======================

If your build includes the **Voices** dock (GUI feature), you get a table:

| Column | Description |
|--------|-------------|
| Label | Voice label (editable) |
| Engine | TTS engine (piper, coqui, bark, etc.) |
| Languages | Supported BCP 47 codes |
| Used By | Entity tags using this voice |
| Actions | **Audition** (play sample), **Assign**, **Retire**, **Export .uvmx** |

Actions:

- **Audition** — Plays the voice's reference sample via ``pron.previewCommand``.
- **Assign** → Opens entity picker to link voice to character.
- **Retire** → Marks voice as retired (hidden from pickers, kept for existing utterances).
- **Export .uvmx** → Saves the binary for backup/sharing.


Creating a Voice Matrix
=======================

Voice matrices are created externally (using the TTS engine's tools) and imported:

1. **Prepare** the voice in your TTS engine (train/fine-tune, export model + embedding).
2. **Package** as ``.uvmx`` (engine-specific format).
3. **Import** in UmbraEdit: **Tools → Voice Manager → Import .uvmx**.
4. UmbraEdit computes SHA-256, stores in Asset Store, adds entry to ``voices.json``.

The ``.uvmx`` format is engine-specific. UmbraEdit treats it as an opaque binary blob with a
metadata header (engine, version, hash).


Per-Edition Voices
==================

In **translation editions** (see :doc:`../translation/editions`), each edition can have its own
voice matrices:

- Edition projects have their own ``umbra/voices.json`` and ``umbra/assets/``.
- On edition creation, voices are **copied without pronunciation/voice_matrix** (``copyPronunciation: false`` default).
- The edition must provide its own voice matrices for the target language.
- Voice codes (``v_abc123``) are preserved across editions for alignment.

This allows the same character to have different voice matrices in different languages/editions
while keeping the same voice code for utterance alignment.


Voice Gates
===========

The gate engine validates voices:

| Gate | Severity | Description |
|------|----------|-------------|
| ``voiceMatrixMissing`` | Block | ``voice_matrix`` attr references unknown voice code |
| ``voiceMatrixCorrupt`` | Block | ``.uvmx`` file missing or SHA-256 mismatch |
| ``voiceMatrixUnknownEngine`` | Advisory | Engine not recognised |
| ``voiceMatrixLangMismatch`` | Advisory | Voice language doesn't match edition language |

Run **Tools → Run Checks** to validate.


Series Bible Voices
===================

In a **Series Bible** (see :doc:`../series-and-import/series-bible`):

- Voice matrices and tone sets from the bible are the **base** for all books in the series.
- Books can override per-character voice matrices (``voice_matrix`` attr on entity).
- Slots allocated from the bible's counter ensure consistency.

Audio staleness (P11) uses the voice matrix from the bible if not overridden in the book.


Next Steps
==========

- :doc:`entity-sheets` — Linking voices to characters (``voice_matrix`` attr)
- :doc:`tones` — Tones modify how a voice sounds
- :doc:`spoken-units` — How voices flow into utterance derivation
- :doc:`../reference/voice-matrix-format` — .uvmx binary format specification
- :doc:`../translation/editions` — Voices in translation editions