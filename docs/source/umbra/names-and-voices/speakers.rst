Speakers
========

.. _umbra_names_and_voices_speakers:

Speaker authoring is the workflow for annotating **who speaks** in your dialogue, so the
audiobook tools know which voice to use. It works in three layers:

1. **Character Sheets** — Define characters, assign **slots** (1, 2, 3...), and link to voice
   matrices.
2. **Annotate Mode** — Gutter chips on dialogue paragraphs show the speaker; click to assign.
3. **%Voice: lines** — Paragraph-level metadata storing ``spk`` (speaker tag), tone, etc.

.. figure:: images/speaker_annotate_mode.png
   :class: dark-light
   :align: center
   :width: 700

   Annotate mode showing speaker chips in the gutter.


Setting Up Characters for Speech
================================

Before annotating, ensure your characters are ready:

1. Open a **Character** note (under **Characters** root folder).
2. Set a tag: ``@tag: alice | Alice``
3. Assign a **slot** in the character's attributes: ``slot: 1``
4. (Optional) Assign a voice matrix: ``voice_matrix: v_abc123``

The slot number (1, 2, 3...) is what you'll use in ``{charN}`` tokens and ``@speaker`` references.


Annotate Mode
=============

Toggle with :kbd:`Alt+Shift+A` or **View → Annotate Mode**.

In this mode, the editor gutter shows **speaker chips** on dialogue paragraphs:

| Chip Style | Meaning |
|------------|---------|
| Solid circle, coloured | Author-assigned speaker (tag resolved) |
| Dashed circle, coloured | Machine proposal (see below) |
| Amber ``?`` | Dialogue detected, no speaker assigned |
| Amber flag | Review needed (flagged by you) |

**Chip colours** are stable hashes of the speaker tag — same character = same colour everywhere.

Assigning a Speaker
-------------------

**Method 1: Click the chip**

1. Click the gutter chip on a dialogue paragraph.
2. Speaker picker opens (type to filter, shows character initials + colour).
3. Select a character → ``%Voice: spk=alice`` line inserted/updated above the paragraph.

**Method 2: Keyboard**

1. Place cursor in a dialogue paragraph.
2. Press :kbd:`Alt+S` → speaker picker opens.
3. Type character name/tag → :kbd:`Enter` to apply.

**Method 3: @speaker reference**

Add ``@speaker: alice`` to the scene/chapter heading. This sets the default speaker for
dialogue in that section (used by machine proposals).


Machine Proposals (Enter Behaviour)
===================================

When you press :kbd:`Enter` at the end of a dialogue paragraph, UmbraEdit proposes the next
speaker based on two heuristics:

1. **Alternation** — Previous two paragraphs alternate A, B → propose A.
2. **Unclosed quote** — Previous paragraph ends with an unclosed quotation mark → propose same
   speaker.

The proposal appears as a **dashed chip** (machine proposal). Accept with :kbd:`Enter` again, or
pick a different speaker.

Settings (in **Preferences → Speakers**):

- ``speakers.proposeAlternation`` (default: on) — Enable alternation proposals.
- ``speakers.addAliasesAutomatically`` (default: off) — Skip alias prompt when picker matches
  exactly one alias.


Split and Merge
===============

**Split** (paragraph level): Place cursor where you want to split → :kbd:`Ctrl+Shift+S` or
right-click → **Split Paragraph**. First part keeps the ``%Voice:`` line; second part gets none.

**Merge** (two paragraphs): Select both → right-click → **Merge Paragraphs**. Keeps the first
part's ``%Voice:`` line. If the second had a different speaker or tone, a notice is shown in the
merge result (the dropped voice is recorded in the merge history).


Review Flags
============

Flag paragraphs for later review (e.g., "check this attribution"):

- :kbd:`Ctrl+Shift+R` or right-click → **Toggle Review Flag**.
- Flagged paragraphs show an **amber flag** on the gutter chip.
- Review flags are stored in ``umbra/cache/review.json`` per document/line.
- Filter in **References → Review** panel.

Use review flags for: "verify attribution", "check tone", "confirm speaker".


Attribution Name Checking
=========================

Dialogue attribution spans (``[attr]said Alice.[/attr]``) are checked against your character
sheets. Names that match **no character or alias** are reported as **unattributed names** (red
underline in annotate mode, advisory gate ``annotationOrphan``).

Example:

.. code-block:: md

   %Voice: spk=alice

   "I'm not sure," [attr]said Alice.[/attr]  ← "Alice" matches character tag → OK

   "Who's there?" [attr]said Bob.[/attr]    ← "Bob" no character → red underline


The %Voice: Line
================

The ``%Voice:`` annotation line stores paragraph-level audio metadata:

.. code-block:: md

   %Voice: spk=alice tone=calm ntone=neutral lang=en

Keys:

| Key | Purpose | Values |
|-----|---------|--------|
| ``spk`` | Speaker tag | Character tag (e.g., ``alice``) or ``~one_off_label`` |
| ``src`` | Source | ``machine`` (proposal) or absent (author) |
| ``tone`` | Dialogue tone | Tone key, optionally with intensity ``calm:2`` |
| ``ntone`` | Narration tone | Tone key for narration paragraphs |
| ``lang`` | BCP 47 language | ``en``, ``es``, ``zh-Hans``, etc. |
| ``scope`` | Scope | ``scene`` (scene-level narration tone) |

``src=machine`` marks a machine proposal (dashed chip). Author-assigned lines have no ``src``.


Next Steps
==========

- :doc:`entity-sheets` — Character sheets, slots, aliases
- :doc:`tones` — Tone definitions and usage
- :doc:`tone-narration-attribution` — Tone, narration tone, and attribution spans
- :doc:`spoken-units` — Utterance derivation for audiobook
- :doc:`../reference/annotation-syntax` — Full %Voice: syntax reference