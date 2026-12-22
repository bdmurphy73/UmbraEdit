Entity Sheets
=============

.. _umbra_names_and_voices_entity_sheets:

**Entity Sheets** (formerly "Character Sheets") are where you define the people, places, things,
and organisations in your story. Each entity gets a **tag**, optional **slot number**, aliases,
attributes, and links to voice/pronunciation data.

Sheets live in ``umbra/sheet.json`` and are edited through the **Characters**, **Locations**,
**Objects**, **Entities**, and **Custom** root folders (one document per entity or grouped).


Entity Kinds
============

| Root Folder | Kind | Typical Use |
|-------------|------|-------------|
| **Characters** | ``character`` | People, narrators, creatures |
| **Locations** | ``location`` | Cities, buildings, rooms, worlds |
| **Objects** | ``object`` | Artifacts, weapons, vehicles, items |
| **Entities** | ``entity`` | Organisations, factions, companies, governments |
| **Custom** | ``custom`` | Anything else (magic systems, diseases, etc.) |

The root folder determines the **kind** and which reference keywords accept the tag
(``@pov`` → Characters, ``@location`` → Locations, etc.).


Creating an Entity
==================

1. Right-click the appropriate root folder (e.g., **Characters**) → **Add Document**.
2. Give it a name (e.g., "Alice Liddell").
3. Add a tag line at the top:

   .. code-block:: md

      # Alice Liddell

      @tag: alice | Alice Liddell

3. (Optional) Assign a **slot** for character tokens and speaker authoring:

   .. code-block:: md

      @attr: slot | 1

4. Add aliases, attributes, and notes below.

The ``@tag`` line makes the entity available for references (``@pov: alice``, ``@char: alice``,
``{char1}`` token, etc.).


Slot Numbers
============

**Slots** (1, 2, 3...) are numeric identifiers for characters. They enable:

- **Character tokens**: ``{char1}``, ``{char1 fn}`` in text → resolved at build.
- **Speaker authoring**: Slot links ``@speaker`` / ``%Voice: spk=`` to the entity.
- **Token resolution**: ``{char1 fn}`` → "Alice" (from entity's ``fn`` attribute).

Assign slots in the entity's attributes:

.. code-block:: md

   @attr: slot | 1
   @attr: fn | Alice
   @attr: ln | Liddell
   @attr: nick | Ally

Slots must be unique per project. The **Character Sheets** view (if available in your build) shows
a table with slot, tag, name, and kind.


Aliases
=======

Add alternative names for referencing:

.. code-block:: md

   @alias: Ally
   @alias: The Girl

Aliases are used by:
- **Speaker picker** — matches typed text against tag, name parts, and aliases.
- **@speaker** / ``%Voice: spk=`` — resolves aliases to the canonical tag.
- **Character tokens** — ``{char1}`` resolves to the entity regardless of alias used.


Attributes
==========

Entities store arbitrary key-value **attributes**. Common ones:

| Attribute | Purpose |
|-----------|---------|
| ``slot`` | Slot number (1, 2, 3...) |
| ``fn`` / ``mn`` / ``ln`` / ``nick`` / ``title`` / ``suffix`` | Name components (for ``{charN attr}`` tokens) |
| ``voice_matrix`` | Voice matrix code (e.g., ``v_abc123``) |
| ``pronunciation`` | Pronunciation data (see :doc:`pronunciation`) |
| ``pron_status`` | Pronunciation status (``todo``, ``done``, ``native``) |
| ``voice_register`` | Typical register (``formal``, ``casual``, ``archaic``) |
| ``relationships`` | Free-text relationships |
| ``kind`` | Entity kind (set by root folder) |
| ``origin`` | ``book`` or ``bible`` (for Series Bible) |

Custom attributes (prefixed ``x_``) are always allowed and never validated.


Pronunciation Integration
=========================

Each entity can have pronunciation data (see :doc:`pronunciation`):

- ``pronunciation`` attribute: list of (lang, respelling, IPA) entries.
- ``pron_status``: ``todo`` | ``done`` | ``native``.
- Used by TTS engines via lexicon export (PLS/XML + JSON).


Series Bible Integration
========================

With a **Series Bible** (see :doc:`../series-and-import/series-bible`), entities can have
``origin: bible``. Bible entities are shared across books in the series:

- Slots allocated from the bible's counter.
- Voice matrices and tone sets from bible are the base (per-book overrides allowed).
- Tokens (``{charN}``) resolve to bible entities when not overridden.

See :doc:`../series-and-import/series-bible`.


Editing in the UI
=================

If your build includes the **Sheets** dock (GUI feature), you get a tabbed table view:

- One tab per kind (Characters, Locations, Objects, Entities, Custom).
- Columns: tag, name, slot, kind, aliases, voice_matrix, pron_status.
- Inline editing, chips for tone/voice, combo editors for kind.

*Note: The Sheets dock is a GUI feature; the underlying JSON (``umbra/sheet.json``) is always
editable as plain text.*


Entity Sheets and Voice
=======================

For audiobook production, the entity sheet links to voice data:

1. **Voice Matrix** (``voice_matrix`` attr) → ``.uvmx`` binary in asset store (role: voiceMatrix).
2. **Tone Set** (from ``tones.json``) → defines available tones for this character.
3. **Pronunciation** → feeds TTS lexicon.

When you assign a speaker in annotate mode (``%Voice: spk=alice``), the system looks up
``alice`` in the sheet, reads ``voice_matrix``, and uses that voice for audiobook utterances.


Next Steps
==========

- :doc:`speakers` — Speaker authoring, annotate mode, %Voice: lines
- :doc:`tones` — Tone definitions
- :doc:`pronunciation` — Pronunciation data and lexicon export
- :doc:`../reference/annotation-syntax` — @attr, @alias, @tag syntax reference
- :doc:`../series-and-import/series-bible` — Series Bible integration