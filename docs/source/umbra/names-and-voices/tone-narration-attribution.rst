Tone, Narration Voice, and Attribution
======================================

.. _umbra_names_and_voices_tone_narration_attribution:

This page covers three related systems for audiobook production: **dialogue tone**, **narration
tone**, and **dialogue attribution** (``[attr]`` spans). Together they tell the audiobook engine
*who speaks*, *how they speak*, and *who is being spoken about*.


Dialogue Tone (``tone=``)
=========================

The ``tone`` key in ``%Voice:`` sets the **emotional/style tone** for a dialogue paragraph.

.. code-block:: md

   %Voice: spk=alice tone=angry:2

   "I've had enough!" Alice shouted.

- **Key** — Tone key from ``tones.json`` (e.g., ``angry``, ``calm``, ``whisper``).
- **Intensity** — Optional ``:1``, ``:2``, ``:3`` (default 1).
- **Applies to** — Dialogue paragraphs only (paragraphs with a ``%Voice:`` line and a speaker).

See :doc:`tones` for defining tones and :doc:`speakers` for annotate mode usage.


Narration Tone (``ntone=``)
===========================

The ``ntone`` key sets the **narrator's vocal style** for narration paragraphs (no speaker).

.. code-block:: md

   %Voice: ntone=narrator_neutral

   The mist hung low over the river, cold and silent.

- **Key** — Tone key with ``appliesTo: narration`` or ``both``.
- **No intensity** — Narration tones typically don't use intensity.
- **Applies to** — Paragraphs without a speaker (no ``spk`` in ``%Voice:``).


Scene-Level Narration Tone (``scope=scene``)
============================================

Set the narration tone for an **entire scene** with ``scope=scene`` on a scene heading:

.. code-block:: md

   ### Scene 1: The River

   %Voice: scope=scene ntone=narrator_neutral

   The mist hung low...

   Alice walked to the water's edge.

   %Voice: spk=alice tone=calm

   "It's cold," she said.

All narration paragraphs in the scene inherit ``ntone=narrator_neutral`` unless overridden by a
paragraph-level ``%Voice: ntone=...``.


Dialogue Attribution (``[attr]`` Spans)
=======================================

**Attribution spans** mark the dialogue tag (``said Alice``, ``asked Bob``) so the audiobook
engine knows *who is speaking the attribution line* and can apply the correct voice.

Syntax:

.. code-block:: md

   "I'm not sure," [attr]said Alice.[/attr]

   "Who's there?" [attr:alice]asked the figure in the doorway.[/attr]

Forms:

| Form | Use Case |
|------|----------|
| ``[attr]text[/attr]`` | Inner text contains the speaker name (``said Alice``). |
| ``[attr:tag]text[/attr]`` | Explicit speaker tag (``tag=alice``) when inner text is ambiguous or missing. |

The attribution span is **not spoken** in the audiobook — it tells the engine "this attribution
belongs to speaker X" so it can:
- Apply the correct voice for the attribution line (if spoken by narrator).
- Link the attribution to the speaker for consistency checks.
- Support **attribution drop** (see below).


Attribution Drop (``attribDropSameVoice`` Gate)
===============================================

When the **narrator speaks the attribution** and the **next dialogue paragraph has the same
speaker**, the attribution is redundant and can be dropped in the audiobook.

Gate ``attribDropSameVoice`` (block) detects this:

.. code-block:: md

   "I'm not sure," [attr]said Alice.[/attr]   ← Narrator says "said Alice"

   %Voice: spk=alice tone=calm

   "I'm not sure about this," Alice said.      ← Same speaker → attribution dropped

The gate blocks ``audio.chapter`` build if ``review.blockPublishOnOpen`` is on and unattributed
drops exist. Configure in **Settings → Review → blockPublishOnOpen**.


Attribution Proposal (``attribProposalOpen`` Gate)
==================================================

When an attribution span's inner text **doesn't match any character**, the gate
``attribProposalOpen`` (advisory) flags it:

.. code-block:: md

   "Who's there?" [attr]asked the stranger.[/attr]  ← "the stranger" no character match

   %Voice: spk=unknown

This is advisory — the proposal UI (GUI) would let you pick the correct character or mark as
"unnamed narrator".


Effective Drop (``effectiveDrop``)
==================================

The function ``effectiveDrop`` (in ``voice.py``) computes whether an attribution should be
dropped, considering:

1. **Attribution span** exists on paragraph.
2. **Next paragraph** has a ``%Voice:`` line with ``spk``.
3. **Speaker matches** (after resolving aliases).
4. **Project setting** ``review.blockPublishOnOpen``.

Returns one of:

- ``keep`` — Speak the attribution.
- ``drop`` — Drop (same speaker).
- ``propose`` — Unclear, show proposal UI.

All 8 combinations (span × character × setting) are tested and covered.


Effective Narration Tone (``effectiveNarrationTone``)
=====================================================

``effectiveNarrationTone(paragraph, sceneTone)`` resolves the narration tone for a paragraph:

1. Paragraph-level ``%Voice: ntone=...`` → use it.
2. Else, scene-level ``%Voice: scope=scene ntone=...`` → use it.
3. Else, project default narration tone (if configured).
4. Else, ``none``.

Used by utterance derivation to tag narration utterances with the correct tone.


Effective Dialogue Tone (``effectiveDialogueTone``)
===================================================

``effectiveDialogueTone(paragraph, sceneTone)`` resolves the dialogue tone:

1. Paragraph-level ``%Voice: tone=...`` → use it.
2. Else, scene-level ``%Voice: scope=scene tone=...`` → use it (if appliesTo dialogue).
3. Else, project default dialogue tone.
4. Else, ``none``.

Used by utterance derivation for dialogue utterances.


Attribution Parsing (``parseAttrSpans``)
========================================

``parseAttrSpans(paragraph)`` extracts ``[attr]`` / ``[attr:tag]`` spans:

.. code-block:: python

   >>> parseAttrSpans('"Hi," [attr]said Alice.[/attr]')
   [(7, 24, 'said Alice')]

   >>> parseAttrSpans('[attr:alice]thought the narrator.[/attr]')
   [(0, 28, 'thought the narrator')]

Returns ``[(start, end, innerText)]``. The explicit tag (after ``:``) is available via the
match object for ``effectiveDrop`` resolution.


Next Steps
==========

- :doc:`speakers` — Speaker authoring workflow
- :doc:`tones` — Tone definitions
- :doc:`spoken-units` — How these flow into utterances
- :doc:`../reference/annotation-syntax` — Full %Voice: and [attr] syntax reference
- :doc:`../reference/voice-matrix-format` — Voice matrix format