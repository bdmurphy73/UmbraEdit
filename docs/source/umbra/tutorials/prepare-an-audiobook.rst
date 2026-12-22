Prepare an Audiobook
====================

.. _umbra_tutorials_prepare_an_audiobook:

This tutorial walks you through preparing your manuscript for audiobook production in
UmbraEdit, from speaker assignment to building the audiobook package.

Prerequisites
=============

- Completed manuscript with chapters/scenes
- Characters defined with slots and voice matrices
- :doc:`first-book` tutorial completed (or equivalent knowledge)


Step 1: Enable Audiobook Format
===============================

1. Open **Metadata** panel → **Audiobook** format.
2. Check **Enabled for Publishing**.
3. Fill in:
   - **ISBN** (audiobook-specific)
   - **Publisher**
   - **Publication Date**
   - **Narrator** (if single narrator) or leave blank for multi-voice
3. Add **Cover** (square, 2400–3200px) — required for audiobook.
4. Save.

The audiobook format is now enabled for builds.


Step 2: Assign Voices to Characters
===================================

Each speaking character needs a **voice matrix** (``.uvmx`` file).

**If you have voice matrices ready:**

1. Open the character's note (under **Characters**).
3. Add ``@attr: voice_matrix | v_abc123`` (the voice code from ``umbra/voices.json``).
4. The voice code maps to a ``.uvmx`` file in the Asset Store.

**If you need to create voice matrices:**

1. Use your TTS engine (Piper, Coqui, Bark, XTTS) to train/fine-tune voices.
3. Export as ``.uvmx`` (engine-specific format).
5. **Tools → Voice Manager → Import .uvmx**.
7. Note the voice code (e.g., ``v_abc123``) and add to character sheets.


Step 3: Assign Speakers to Dialogue (Annotate Mode)
===================================================

**Annotate Mode** (:kbd:`Alt+Shift+A`) is the primary workflow:

1. Open a chapter document.
2. Press :kbd:`Alt+Shift+A` → Annotate Mode on.
3. **Gutter chips** appear on dialogue paragraphs:
   - Amber ``?`` = no speaker assigned
   - Dashed = machine proposal
   - Solid = assigned
7. Click a chip → **Speaker Picker** opens.
8. Select character → ``%Voice: spk=tag`` inserted.

**Keyboard shortcut:** :kbd:`Alt+S` on a paragraph opens the picker.

**Enter proposals:** At end of dialogue paragraph, press :kbd:`Enter` → machine proposes
next speaker (alternation or unclosed quote). Dashed chip = proposal. Accept with :kbd:`Enter`.


Step 4: Add Narration Tone
==========================

Narration paragraphs (no speaker) get a **narration tone** via ``ntone``:

.. code-block:: md

   %Voice: ntone=narrator_neutral

   The rain fell steadily on the cobblestones.

**Scene-level narration tone** (applies to all narration in scene):

.. code-block:: md

   ### Scene 1

   %Voice: scope=scene ntone=narrator_neutral

   The rain fell...

Define tones in **Metadata → Tones** (or edit ``umbra/tones.json``).


Step 5: Add Attribution Spans
=============================

Mark dialogue tags so the audiobook engine knows who speaks them:

.. code-block:: md

   "I'm not sure," [attr]said Mara.[/attr]

   "Who's there?" [attr:mara]asked the figure in the doorway.[/attr]

- ``[attr]text[/attr]`` — Inner text contains speaker name.
- ``[attr:tag]text[/attr]`` — Explicit tag when inner text ambiguous.

**Attribution drop:** If narrator speaks attribution and next dialogue has same speaker,
the attribution is dropped in audio (gate ``attribDropSameVoice``).


Step 4: Add Pronunciation (Optional but Recommended)
=====================================================

For names, places, and special terms:

1. Open character/location note.
3. Add pronunciation attribute:

   .. code-block:: md

      @attr: pronunciation | [{"lang": "en", "respelling": "MAR-ah", "ipa": "/ˈmɛəɹə/", "status": "done"}]
      @attr: pron_status | done

4. **Tools → Export Lexicon** generates PLS/XML + JSON for TTS engines.

See :doc:`../../umbra/names-and-voices/pronunciation`.


Step 5: Run Audio Gates (Quality Checks)
========================================

**Tools → Run Checks** (or **Manuscript Build → Run Gates**) runs audio gates:

| Gate | Severity | Checks |
|------|----------|--------|
| ``speakerUnassigned`` | Block | Dialogue without speaker |
| ``voiceMatrixMissing`` | Block | Character has no ``voice_matrix`` |
| ``voiceMatrixCorrupt`` | Block | ``.uvmx`` file missing/corrupt |
| ``attribDropSameVoice`` | Block | Attribution dropped, same speaker |
| ``utteranceStale`` | Advisory | Source text changed since last build |

Fix all **Block** issues before building the audiobook package.


Step 5: Build the Audiobook Package
===================================

1. **Tools → Build Audiobook** (or ``python -m umbraedit audio-book <edition_id>``).
2. Select edition (or "main" for primary).
3. Click **Build**.

The audiobook package is created at:

.. code-block:: text

   audio/<edition_id>/
   ├── manifest.json          # Package manifest
   ├── cover.jpg              # Audiobook cover
   ├── chapters/              # Per-chapter utterance JSONL
   │   ├── ch01.jsonl
   │   └── ...
   ├── voices/                # Voice matrix files (.uvmx)
   │   ├── v_abc123.uvmx
   │   └── ...
   ├── lexicon.en.pls         # Pronunciation lexicon (PLS/XML)
   ├── lexicon.en.json        # Pronunciation lexicon (JSON)
   ├── voices.json            # Voice registry
   ├── characters.json        # Character info for manifest
   └── tones.json             # Tone definitions

The package is a complete, self-contained audiobook production deliverable.


Step 5: Distribute
===================

The audiobook package (``audio/<edition_id>/``) can be:

- Sent to a narrator/studio for recording reference
- Fed to a TTS pipeline (utterances → TTS → audio files)
- Submitted to platforms (Audible, Findaway, etc.) with manifest + audio files
- Archived as production master


Quality Checklist Before Distribution
=====================================

- [ ] All dialogue has speaker assigned (no amber ``?`` chips)
- [ ] All speaking characters have ``voice_matrix`` assigned
- [ ] All voice matrices (``.uvmx``) present and valid
- [ ] Audiobook cover added (square, 2400–3200px)
- [ ] Audiobook ISBN, narrator, publisher filled in Metadata
- [ ] All audio gates pass (Tools → Run Checks)
- [ ] Pronunciation lexicon exported for unusual names
- [ ] Audiobook package builds without errors


Troubleshooting
===============

| Issue | Solution |
|-------|----------|
| "Voice matrix missing for character X" | Add ``@attr: voice_matrix | v_xxx`` to character sheet |
| "Voice matrix corrupt" | Re-import ``.uvmx`` via Voice Manager |
| "Speaker unassigned" | Use Annotate Mode (Alt+Shift+A) to assign speakers |
| "Utterance stale" | Re-build audiobook package (source text changed) |
| "Cover missing for audiobook" | Add square cover (2400–3200px) in Metadata → Audiobook → Cover |
| "Attribution drop blocked" | Review attribution spans — same speaker on next dialogue? |


Next Steps
==========

- :doc:`../../umbra/names-and-voices/speakers` — Speaker authoring deep dive
- :doc:`../../umbra/names-and-voices/voices` — Voice matrix management
- :doc:`../../umbra/names-and-voices/pronunciation` — Pronunciation & lexicon
- :doc:`../../output/audiobook-package` — Audiobook package structure
- :doc:`../../umbra/output/publishing` — Publish package (includes audiobook)