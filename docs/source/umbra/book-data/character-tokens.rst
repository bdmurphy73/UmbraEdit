Character Tokens
================

.. _umbra_book_data_character_tokens:

**Character Tokens** let you reference characters by their **slot number** in your manuscript
text. At build time, tokens are resolved to the character's name or a specific attribute
(first name, last name, etc.) from the character sheet.

This avoids hard-coding names and ensures consistency — if you rename a character in the
sheet, all tokens update automatically.


Token Syntax
============

.. code-block:: md

   {char1} walked into the room. {char1 fn} smiled at {char2 ln}.

Syntax:
- ``{charN}`` — Full name (default: ``full_name`` attribute)
- ``{charN attr}`` — Specific attribute

``N`` = slot number (1, 2, 3...) assigned in the character sheet.
``attr`` = attribute key (see below).


Attribute Keys
==============

| Key | Resolves To |
|-----|-------------|
| (empty) / ``full_name`` | ``title`` + ``fn`` + ``mn`` + ``ln`` + ``suffix`` |
| ``fn`` | First name |
| ``mn`` | Middle name |
| ``ln`` | Last name |
| ``nick`` | Nickname |
| ``title`` | Title (Mr., Dr., Captain, etc.) |
| ``suffix`` | Suffix (Jr., Sr., III, etc.) |
| ``x_*`` | Custom attributes (e.g., ``x_hair_color``) |

Custom attributes (prefixed ``x_``) are always allowed.


Assigning Slots
===============

1. Open the character's note (under **Characters** root folder).
2. Ensure it has a tag: ``@tag: alice | Alice Liddell``
3. Add a slot attribute:

   .. code-block:: md

      @attr: slot | 1

4. Fill in name attributes:

   .. code-block:: md

      @attr: fn | Alice
      @attr: mn | Pleasance
      @attr: ln | Liddell
      @attr: nick | Ally

Slots must be **unique** per project (no two characters with slot 1).


Token Resolution
================

At manuscript build (or preview), the tokenizer resolves tokens:

1. Finds all ``{charN ...}`` patterns in the text.
2. Looks up the character with ``slot = N`` in the sheet.
3. Replaces token with the attribute value (or full name).
4. If slot unassigned or attribute empty → token left in place, unresolved recorded.

**Unresolved tokens** are reported in the build output and via the gate ``tokenUnresolved``
(advisory).


Examples
========

**Full name:**

.. code-block:: md

   {char1} entered the room.
   → Alice Liddell entered the room.

**First name:**

.. code-block:: md

   "Hello, {char1 fn}!" said Bob.
   → "Hello, Alice!" said Bob.

**Last name:**

.. code-block:: md

   {char2 ln} frowned.
   → Smith frowned.

**Nickname:**

.. code-block:: md

   Everyone called her {char1 nick}.
   → Everyone called her Ally.

**Custom attribute:**

.. code-block:: md

   Her {char1 x_hair_color} hair caught the light.
   → Her auburn hair caught the light.


Nested in Formatting
====================

Tokens work inside formatting:

.. code-block:: md

   **{char1}** is the protagonist.

   *{char1 fn} smiled.*

   [image:a1b2c3d4|{char1} on the cover]


In Front/Back Matter Pages
==========================

Tokens work in page type templates and content:

.. code-block:: json

   "template": "For {{custom.dedicationName}} — also known as {char1 nick}."

Resolves at page render time.


In Dialogue
===========

Tokens are **not** resolved inside ``%Voice:`` lines (those use speaker tags directly).
But they work in the dialogue text itself:

.. code-block:: md

   %Voice: spk=alice

   "My name is {char1}," she said.


Token Gates
===========

| Gate | Severity | Description |
|------|----------|-------------|
| ``tokenUnresolved`` | Advisory | Slot unassigned or attribute empty |
| ``tokenInvalidSlot`` | Block | Slot number not a positive integer |
| ``tokenInvalidAttr`` | Advisory | Unknown attribute key (not in known set, not ``x_*``) |

Run **Tools → Run Checks** to check for unresolved tokens.


Character Tokens in Translations
================================

In **editions** (translations), character tokens resolve using the **edition's character
sheet** (which may have localised names).

- Source project: ``{char1 fn}`` → "Alice"
- Edition (zh-Hans): ``{char1 fn}`` → "爱丽丝" (if edition sheet has Chinese name)

The slot number stays the same; only the resolved value changes.


Series Bible Integration
========================

With a **Series Bible** (see :doc:`../series-and-import/series-bible`):

- Bible entities have slots allocated from the bible's counter.
- Books inherit bible entities; can override per-book.
- ``{charN}`` resolves to bible entity if not overridden in book.

See :doc:`../series-and-import/series-bible`.


Next Steps
==========

- :doc:`entity-sheets` — Character sheets, slots, attributes
- :doc:`tokens` — Technical reference for token resolution
- :doc:`../reference/annotation-syntax` — Token syntax reference
- :doc:`../translation/editions` — Tokens in translation editions