Voice Matrix Format (.uvmx)
===========================

.. _umbra_reference_voice_matrix_format:

The **voice matrix** (``.uvmx``) is a binary file containing a complete, frozen voice definition
for a TTS engine. It is the **definitive voice** stored as a content-addressed asset (role:
``voiceMatrix``).


File Structure
==============

The ``.uvmx`` file is an engine-specific binary blob with a standard metadata header:

.. code-block:: text

   UMVX v1
   engine: piper
   version: 1
   sha256: a1b2c3d4e5f6...
   label: Alice - Calm Narrator
   languages: en,en-US
   sample_rate: 22050
   speaker_count: 1
   model_ref: piper/en_US-lessac-medium
   embedding_sha256: f7e8d9c0...
   config_json: {"noise_scale": 0.667, "length_scale": 1.0}
   [binary payload...]


Header Fields
-------------

| Field | Type | Description |
|-------|------|-------------|
| ``engine`` | string | TTS engine identifier (piper, coqui, bark, xtts, etc.) |
| ``version`` | int | Format version (currently 1) |
| ``sha256`` | string | SHA-256 of entire file (for integrity) |
| ``label`` | string | Human-readable label |
| ``languages`` | list[str] | BCP 47 codes |
| ``sample_rate`` | int | Audio sample rate (Hz) |
| ``speaker_count`` | int | Number of speakers in model |
| ``model_ref`` | string | Engine-specific model reference |
| ``embedding_sha256`` | string | SHA-256 of speaker embedding |
| ``config_json`` | string | JSON config for engine |
| ``binary_payload`` | bytes | Engine-specific voice data |


Content-Addressed Storage
=========================

Voice matrices are stored in the **Asset Store** (``umbra/assets/``) by SHA-256:

- Path: ``umbra/assets/{sha256[:2]}/{sha256}.uvmx``
- Role: ``voiceMatrix``
- Deduplicated — same content = same file


Voice Store Registry
====================

The ``umbra/voices.json`` maps **voice codes** to asset IDs:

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

- ``code`` = ``v_`` + first 8 hex of SHA-256.
- Used in ``%Voice: spk=alice`` → entity's ``voice_matrix`` attr → voice code → asset → .uvmx.


Engine-Specific Payloads
========================

Each TTS engine defines its own binary payload format. UmbraEdit treats it as opaque.

**Piper** (``engine: piper``):
- ONNX model + speaker embedding + config.json
- Payload: concatenated model.onnx + embedding.bin + config.json

**Coqui TTS** (``engine: coqui``):
- PyTorch model + speaker embedding + config.json

**Bark** (``engine: bark``):
- Model weights + speaker embedding + config

**XTTS v2** (``engine: xtts``):
- Model + speaker embedding + language config


Creating a Voice Matrix
=======================

1. **Train/fine-tune** voice in your TTS engine.
2. **Export** model + embedding + config.
3. **Package** as .uvmx:
   - Write header (JSON, newline-terminated).
   - Append binary payload.
   - Compute SHA-256 of entire file.
   - Update header ``sha256`` field.
3. **Import** in UmbraEdit: **Tools → Voice Manager → Import .uvmx**.
   - Validates header, computes SHA-256, stores in Asset Store, updates voices.json.


Voice Matrix in Audiobook Build
===============================

During audiobook build (``audio.py``):

1. Utterance derivation resolves speaker → entity → ``voice_matrix`` attr → voice code.
2. Voice code → ``voices.json`` → ``assetId``.
3. Asset ID → Asset Store → loads ``.uvmx`` binary.
4. Binary passed to TTS engine for utterance synthesis.


Voice Matrix Gates
==================

| Gate | Severity | Description |
|------|----------|-------------|
| ``voiceMatrixMissing`` | Block | ``voice_matrix`` attr references unknown code |
| ``voiceMatrixCorrupt`` | Block | .uvmx missing or SHA-256 mismatch |
| ``voiceMatrixUnknownEngine`` | Advisory | Engine not recognised |
| ``voiceMatrixLangMismatch`` | Advisory | Voice language ≠ edition language |

Run **Tools → Run Checks** to validate.


Series Bible & Editions
=======================

- **Series Bible** — Base voice matrices shared across series. Books inherit, can override.
- **Editions** — Own ``voices.json`` and Asset Store. Voices copied on creation (without
  pronunciation). Edition provides its own language-specific matrices.

See :doc:`../series-and-import/series-bible`, :doc:`../translation/editions`.


Next Steps
==========

- :doc:`voices` — Voice management workflow
- :doc:`tones` — Tone definitions
- :doc:`spoken-units` — Utterance derivation
- :doc:`audio` — Audio package build