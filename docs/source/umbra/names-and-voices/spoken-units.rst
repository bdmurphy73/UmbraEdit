Spoken Units
============

.. _umbra_names_and_voices_spoken_units:

**Spoken units** (utterances) are the atomic pieces of audio in an audiobook. Each utterance
represents one continuous segment of speech by a single voice — a line of dialogue, a narration
paragraph, or an attribution. The audiobook build derives utterances from your manuscript text,
using ``%Voice:`` lines, speaker tags, tones, and attribution spans.


Utterance Derivation
====================

**``deriveUtterances()``** (in ``umbra/utterances.py``) is the core function. It takes:

- Chapter handle
- Chapter text (Markdown)
- Project/index (for entity sheets, voice store)
- Voice store (for voice matrices)

And returns a list of **Utterance** objects, each with:

| Field | Description |
|-------|-------------|
| ``id`` | Unique utterance ID (ULID) |
| ``text`` | The text to be spoken |
| ``speaker`` | Character tag (or ``narrator``) |
| ``voice`` | Voice matrix code (e.g., ``v_abc123``) |
| ``pause_after_ms`` | Pause after this utterance (ms) |
| ``attribution`` | List of attribution spans |
| ``skip`` | ``"attribution"`` if dropped, else ``None`` |
| ``pron`` | Pronunciation spans (from P07) |
| ``kind`` | ``dialogue`` | ``narration`` | ``attribution`` |
| ``tone`` | Dialogue tone key |
| ``toneI`` | Tone intensity (1–3) |
| ``lang`` | BCP 47 language code |
| ``content_hash`` | SHA-256 of source text (for staleness) |


Derivation Rules
================

The derivation walks the chapter text paragraph by paragraph:

1. **Paragraph with ``%Voice: spk=...``** → **Dialogue utterance**
   - Speaker = ``spk`` (resolved via aliases).
   - Voice = entity's ``voice_matrix``.
   - Tone = ``tone`` (with intensity).
   - Pause = based on paragraph break / scene break.

2. **Paragraph with ``%Voice: ntone=...`` (no ``spk``)** → **Narration utterance**
   - Speaker = ``narrator``.
   - Voice = narrator's voice matrix (from audiobook format config or default).
   - Tone = ``ntone``.
   - Pause = paragraph break.

3. **Paragraph with ``[attr]`` span** → **Attribution utterance** (if not dropped)
   - Speaker = narrator (or attribution speaker if explicit).
   - Voice = narrator's voice.
   - Kind = ``attribution``.
   - **Dropped** if ``effectiveDrop`` returns ``drop`` (same speaker as next dialogue).

4. **Paragraph with no ``%Voice:`` and no dialogue** → Narration (default narrator voice).


Pause Calculation
=================

Pause after each utterance:

| Context | Pause (ms) |
|---------|------------|
| Default | 250 |
| Paragraph break | 600 |
| Scene break (``###``) | 1200 |
| Chapter break (``##``) | 2000 |
| Partition break (``#``) | 3000 |

Customise via settings: ``audio.minPauseMs``, ``audio.paragraphPauseMs``, etc.


Attribution Handling
====================

``[attr]said Alice.[/attr]`` spans are extracted per paragraph. The ``effectiveDrop`` logic:

1. Current paragraph has ``[attr]`` span.
2. Next paragraph has ``%Voice: spk=X``.
2. If speaker matches (after alias resolution) → **drop** (skip attribution utterance).
3. If speaker differs or no next paragraph → **keep** (create attribution utterance).
4. If ``attribDropSameVoice`` gate blocks → **keep** (flag for review).

The ``skip`` field on the utterance is set to ``"attribution"`` when dropped.


Pronunciation Spans
===================

``%Para:`` notes (translation) and ``[utt:...]`` spans (utterance override) can carry
pronunciation data. During derivation, pronunciation spans from the **pronunciation lexicon**
(P07) are attached to matching words in the utterance text.

Each pronunciation span in the utterance:

.. code-block:: json

   {
     "start": 12,
     "end": 17,
     "tag": "alice",
     "respelling": "AL-iss",
     "ipa": "/ˈæl.ɪs/"
   }

These are passed to the TTS engine for precise pronunciation control.


Utterance Override (``[utt:...]``)
==================================

For fine-grained control, override an utterance with a shortcode:

.. code-block:: md

   %Voice: spk=alice

   "I'm not sure," [utt:{"voice":"v_xyz789","pause_after_ms":800}]Alice said.[/utt]

The ``[utt:...]`` shortcode contains a JSON object with optional overrides:

| Field | Overrides |
|-------|-----------|
| ``voice`` | Voice matrix code |
| ``pause_after_ms`` | Pause after (ms) |
| ``skip`` | ``"attribution"`` to force drop |
| ``tone`` | Tone override |
| ``lang`` | Language override |

Use sparingly — prefer ``%Voice:`` lines for standard cases.


Audio Staleness (P11)
=====================

Utterances carry a **content hash** (``content_hash``) of their source text. During audiobook
build, if the source paragraph's hash differs from the utterance's ``content_hash``, the
utterance is marked **stale** and re-derived.

Staleness also checks:

- **Voice matrix hash** — if the voice matrix file changed.
- **Pronunciation hash** — if lexicon entries changed.
- **Tone hash** — if tone definitions changed.

Stale utterances are re-queued for synthesis. This ensures audio stays in sync with text edits.


Utterance Export
================

The audiobook package includes utterances as **JSONL** (one JSON object per line) per chapter:

.. code-block:: json

   {"id":"01H...","text":"The mist hung low...","speaker":"narrator","voice":"v_narrator","pause_after_ms":600,"attribution":[],"pron":[],"kind":"narration","tone":null,"toneI":0,"lang":"en","content_hash":"a1b2c3d4"}
   {"id":"01H...","text":"It's cold,\" [attr]said Alice.[/attr]","speaker":"alice","voice":"v_abc123","pause_after_ms":250,"attribution":[{"start":12,"end":28,"text":"said Alice"}],"pron":[],"kind":"dialogue","tone":"calm","toneI":1,"lang":"en","content_hash":"e5f6g7h8"}

Files: ``audio/{edition}/chapters/{handle}.jsonl``


Utterance Gates
===============

| Gate | Severity | Description |
|------|----------|-------------|
| ``speakerUnassigned`` | Block | Dialogue utterance with no speaker |
| ``voiceMatrixMissing`` | Block | Speaker's ``voice_matrix`` unknown |
| ``utteranceStale`` | Advisory | Utterance content hash mismatch |
| ``attribDropSameVoice`` | Block | Attribution dropped but same speaker (review) |
| ``attribProposalOpen`` | Advisory | Attribution name unresolved |

Run **Tools → Run Checks** (audio gates) before audiobook build.


Next Steps
==========

- :doc:`speakers` — Speaker authoring workflow
- :doc:`tones` — Tone definitions
- :doc:`pronunciation` — Pronunciation in utterances
- :doc:`utterances` — Utterance record format (developer)
- :doc:`audio` — Audio package build (developer)