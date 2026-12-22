Tones
=====

.. _umbra_names_and_voices_tones:

**Tones** are named vocal styles (e.g., ``calm``, ``angry``, ``whisper``) with optional intensity
levels (1–3). They apply to dialogue (``tone``) or narration (``ntone``) and are used by the
audiobook engine to select or modulate the voice.

Tones are defined in ``umbra/tones.json`` and can be edited via the **Tone Set** dialog (GUI
feature) or by editing the JSON directly.


Tone Definition
===============

Each tone has:

| Field | Description |
|-------|-------------|
| ``key`` | Unique identifier (e.g., ``calm``, ``angry``) |
| ``label`` | Human-readable name |
| ``appliesTo`` | ``dialogue``, ``narration``, or ``both`` |
| ``audioHint`` | Free text for TTS engine (e.g., ``"lower pitch, slower rate"``) |
| ``order`` | Sort order in pickers |
| ``defaultIntensity`` | Default intensity (1–3) if not specified |

Example ``tones.json``:

.. code-block:: json

   {
     "v": 1,
     "tones": [
       { "key": "calm", "label": "Calm", "appliesTo": "both", "audioHint": "steady, even pace", "order": 10 },
       { "key": "angry", "label": "Angry", "appliesTo": "dialogue", "audioHint": "higher pitch, faster, louder", "order": 20 },
       { "key": "whisper", "label": "Whisper", "appliesTo": "dialogue", "audioHint": "breathy, very quiet", "order": 30 },
       { "key": "excited", "label": "Excited", "appliesTo": "dialogue", "audioHint": "higher pitch, faster", "order": 40 },
       { "key": "sad", "label": "Sad", "appliesTo": "both", "audioHint": "lower pitch, slower, softer", "order": 50 },
       { "key": "narrator_neutral", "label": "Narrator Neutral", "appliesTo": "narration", "audioHint": "clear, even, storytelling", "order": 100 }
     ]
   }


Intensity Levels
================

Tones support **intensity 1–3** (default: 1). Specify in ``%Voice:`` as ``tone=key:intensity``:

.. code-block:: md

   %Voice: spk=alice tone=angry:3

   "I've had enough!" Alice shouted.

   %Voice: spk=alice tone=angry

   "I'm angry," Alice said firmly.

   %Voice: spk=alice tone=angry:1

   "I'm a bit annoyed," Alice muttered.

Intensity is passed to the TTS engine via the voice matrix or as a runtime parameter.


Applies To: Dialogue vs Narration
=================================

``appliesTo`` controls where the tone appears in pickers:

- ``dialogue`` — Appears in dialogue tone picker (``tone=``).
- ``narration`` — Appears in narration tone picker (``ntone=``).
- ``both`` — Appears in both.

Narration tones (``ntone``) set the **narrator's voice style** for a paragraph or scene
(``scope=scene``).


Scene-Level Narration Tone
==========================

Use ``scope=scene`` on a ``%Voice:`` line at the start of a scene to set the narration tone
for the entire scene:

.. code-block:: md

   ## Chapter 3

   ### Scene 1

   %Voice: scope=scene ntone=narrator_neutral

   The mist hung low over the river...

All narration paragraphs in this scene inherit ``ntone=narrator_neutral`` unless overridden by
a paragraph-level ``%Voice: ntone=...``.


Tone Set Dialog (GUI)
=====================

If your build includes the **Tone Set** dialog (GUI feature), you get:

- Table of tones with columns: key, label, appliesTo, audioHint, order.
- Add/remove/reorder rows.
- Inline editing of all fields.
- **Seed Defaults** button — populates with a standard set (calm, angry, whisper, excited, sad,
  narrator_neutral, etc.).
- Import/export JSON.

The tone set is stored in ``umbra/tones.json`` per project (or inherited from Series Bible).


Using Tones in Writing
======================

In **Annotate Mode** (:kbd:`Alt+Shift+A`):

1. Click the tone area on a dialogue paragraph's ``%Voice:`` line (or press a tone shortcut).
2. Tone picker shows applicable tones (dialogue tones for ``tone=``, narration for ``ntone=``).
3. Select a tone → intensity submenu (1/2/3) appears.
4. ``%Voice:`` line updated: ``tone=angry:2``.

For narration tone, use ``ntone=`` on a narration paragraph or ``scope=scene`` on a scene
heading.


Tone Gates
==========

The gate engine validates tones:

| Gate | Severity | Description |
|------|----------|-------------|
| ``toneUnknown`` | Block | ``tone``/``ntone`` references unknown tone key |
| ``toneNotApplicable`` | Advisory | Tone used where ``appliesTo`` doesn't match (e.g., narration-only tone on dialogue) |
| ``toneIntensityInvalid`` | Block | Intensity not 1–3 |

Run **Tools → Run Checks** to validate.


Series Bible and Editions
=========================

- **Series Bible** defines the base tone set. Books inherit and can override.
- **Editions** (translations) inherit the source project's tone set; can add language-specific
  tones.

See :doc:`../series-and-import/series-bible` and :doc:`../translation/editions`.


Next Steps
==========

- :doc:`tone-narration-attribution` — Tone, narration tone, and attribution spans
- :doc:`entity-sheets` — Linking tones to characters (``voice_register`` attr)
- :doc:`spoken-units` — How tones flow into utterance derivation
- :doc:`../reference/voice-matrix-format` — Voice matrix format (stores tone samples)